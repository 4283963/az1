import asyncio
import logging
import time
from concurrent import futures
from collections import defaultdict

import grpc
from grpc_reflection.v1alpha import reflection

from .config import (
    GRPC_HOST,
    GRPC_PORT,
    MAX_CONCURRENT_MIXES,
    MAX_QUEUE_SIZE,
    MIX_TIMEOUT_SECONDS,
)
from .ffmpeg_mixer import FFmpegMixer
import audio_mixer_pb2 as pb2
import audio_mixer_pb2_grpc as pb2_grpc

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class ConcurrencyLimiter:
    def __init__(self, max_concurrent: int, max_queue: int):
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.max_queue = max_queue
        self._queue_count = 0
        self._lock = asyncio.Lock()
        self._active_projects = set()
        self._project_lock = asyncio.Lock()

    async def acquire(self, project_id: str) -> bool:
        async with self._lock:
            if self._queue_count >= self.max_queue:
                return False
            self._queue_count += 1

        try:
            await self.semaphore.acquire()
            return True
        finally:
            async with self._lock:
                self._queue_count -= 1

    def release(self):
        self.semaphore.release()

    async def try_acquire_project(self, project_id: str) -> bool:
        async with self._project_lock:
            if project_id in self._active_projects:
                return False
            self._active_projects.add(project_id)
            return True

    def release_project(self, project_id: str):
        async def _release():
            async with self._project_lock:
                self._active_projects.discard(project_id)
        asyncio.create_task(_release())

    @property
    def queue_count(self) -> int:
        return self._queue_count


class AudioMixerServicer(pb2_grpc.AudioMixerServiceServicer):
    def __init__(self):
        self.mixer = FFmpegMixer()
        self.limiter = ConcurrencyLimiter(MAX_CONCURRENT_MIXES, MAX_QUEUE_SIZE)
        self._request_counts = defaultdict(int)
        self._window_start = time.time()
        self._rate_limit_window = 60
        self._max_requests_per_minute = 30

    def _check_rate_limit(self) -> bool:
        now = time.time()
        if now - self._window_start > self._rate_limit_window:
            self._request_counts.clear()
            self._window_start = now
        return sum(self._request_counts.values()) < self._max_requests_per_minute

    async def MixAudio(self, request: pb2.MixRequest, context) -> pb2.MixResponse:
        project_id = request.project_id or "unknown"
        start_time = time.time()

        logger.info(
            f"[MixAudio] Received request - project: {project_id}, "
            f"tracks: {len(request.tracks)}, duration: {request.total_duration}s"
        )

        if not self._check_rate_limit():
            logger.warning(f"[MixAudio] Rate limit exceeded - rejecting {project_id}")
            context.set_code(grpc.StatusCode.RESOURCE_EXHAUSTED)
            context.set_details("Rate limit exceeded. Please try again later.")
            return pb2.MixResponse(
                status="failed",
                error_message="Rate limit exceeded. Please try again later.",
            )

        if not await self.limiter.try_acquire_project(project_id):
            logger.warning(
                f"[MixAudio] Duplicate request rejected - "
                f"project {project_id} already processing"
            )
            context.set_code(grpc.StatusCode.ALREADY_EXISTS)
            context.set_details("Project is already being processed.")
            return pb2.MixResponse(
                status="failed",
                error_message="Project is already being processed.",
            )

        acquired = False
        try:
            acquired = await self.limiter.acquire(project_id)
            if not acquired:
                logger.warning(
                    f"[MixAudio] Queue full - rejecting {project_id}. "
                    f"Current queue size: {self.limiter.queue_count}"
                )
                context.set_code(grpc.StatusCode.RESOURCE_EXHAUSTED)
                context.set_details(
                    "Server is busy. Queue is full. Please try again later."
                )
                return pb2.MixResponse(
                    status="failed",
                    error_message="Server is busy. Please try again later.",
                )

            logger.info(
                f"[MixAudio] Started processing {project_id} - "
                f"queue: {self.limiter.queue_count}"
            )

            try:
                response = await asyncio.wait_for(
                    self.mixer.mix_audio(request),
                    timeout=MIX_TIMEOUT_SECONDS + 10,
                )
            except asyncio.TimeoutError:
                logger.error(f"[MixAudio] Global timeout for {project_id}")
                return pb2.MixResponse(
                    status="failed",
                    error_message=f"Processing timeout after {MIX_TIMEOUT_SECONDS}s",
                    process_duration=time.time() - start_time,
                )

            process_duration = time.time() - start_time
            response.process_duration = process_duration

            logger.info(
                f"[MixAudio] Completed {project_id} - "
                f"status: {response.status}, duration: {process_duration:.2f}s"
            )

            if response.status == "failed":
                context.set_code(grpc.StatusCode.INTERNAL)
                context.set_details(response.error_message)

            return response

        except Exception as e:
            logger.exception(f"[MixAudio] Unexpected error for {project_id}")
            return pb2.MixResponse(
                status="failed",
                error_message=str(e),
                process_duration=time.time() - start_time,
            )
        finally:
            if acquired:
                self.limiter.release()
            self.limiter.release_project(project_id)


async def serve():
    server = grpc.aio.server(futures.ThreadPoolExecutor(max_workers=10))

    servicer = AudioMixerServicer()
    pb2_grpc.add_AudioMixerServiceServicer_to_server(servicer, server)

    SERVICE_NAMES = (
        pb2.DESCRIPTOR.services_by_name["AudioMixerService"].full_name,
        reflection.SERVICE_NAME,
    )
    reflection.enable_server_reflection(SERVICE_NAMES, server)

    listen_addr = f"{GRPC_HOST}:{GRPC_PORT}"
    server.add_insecure_port(listen_addr)

    logger.info(f"Starting AudioMixer gRPC server on {listen_addr}")
    await server.start()
    logger.info("Server started successfully")

    await server.wait_for_termination()


if __name__ == "__main__":
    asyncio.run(serve())
