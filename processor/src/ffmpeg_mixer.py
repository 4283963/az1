import asyncio
import tempfile
import uuid
from pathlib import Path
from typing import List
import logging

from .config import (
    FFMPEG_PATH,
    OUTPUT_DIR,
    DOWNLOAD_BASE_URL,
    AUDIO_UPLOADS_DIR,
    MIX_TIMEOUT_SECONDS,
)
from .video_renderer import VideoRenderer

import audio_mixer_pb2 as pb2

logger = logging.getLogger(__name__)


class FFmpegMixer:
    def __init__(self):
        self.ffmpeg_path = FFMPEG_PATH
        self.video_renderer = VideoRenderer()

    def _resolve_file_path(self, file_path: str) -> Path:
        path = Path(file_path)
        if path.is_absolute():
            return path
        return (AUDIO_UPLOADS_DIR / path).resolve()

    def _build_filter_complex(self, tracks: List[pb2.AudioTrack], total_duration: float) -> str:
        filters = []
        track_labels = []

        for i, track in enumerate(tracks):
            input_label = f"[{i}:a]"
            delay_ms = int(track.start_timestamp * 1000)
            volume = track.volume

            chain = f"{input_label}"

            if delay_ms > 0:
                chain += f"adelay={delay_ms}|{delay_ms}"

            if volume != 1.0:
                if delay_ms > 0:
                    chain += ","
                chain += f"volume={volume}"

            fade_parts = []
            if track.fade_in and track.fade_in > 0:
                fade_parts.append(f"afade=t=in:st={track.start_timestamp}:d={track.fade_in}")
            if track.fade_out and track.fade_out > 0:
                fade_out_start = track.start_timestamp + track.duration - track.fade_out
                fade_parts.append(f"afade=t=out:st={max(fade_out_start, 0)}:d={track.fade_out}")

            if fade_parts:
                if delay_ms > 0 or volume != 1.0:
                    chain += ","
                chain += ",".join(fade_parts)

            output_label = f"[track{i}]"
            filters.append(f"{chain}{output_label}")
            track_labels.append(output_label)

        mix_inputs = "".join(track_labels)
        amix = f"{mix_inputs}amix=inputs={len(tracks)}:duration=first:dropout_transition=0"

        apad = f",apad=whole_dur={total_duration}"
        filters.append(f"{amix}{apad}[mixed]")

        final = "[mixed]loudnorm=I=-16:TP=-1.5:LRA=11[out]"
        filters.append(final)

        return ";".join(filters)

    async def _mix_audio_only(self, request: pb2.MixRequest, output_path: Path) -> bool:
        input_args = []
        for track in request.tracks:
            file_path = self._resolve_file_path(track.file_path)
            if not file_path.exists():
                raise FileNotFoundError(f"Audio file not found: {track.file_path}")
            input_args.extend(["-i", str(file_path)])

        filter_complex = self._build_filter_complex(list(request.tracks), request.total_duration)

        cmd = [
            self.ffmpeg_path,
            "-y",
            *input_args,
            "-filter_complex", filter_complex,
            "-map", "[out]",
            "-t", str(request.total_duration),
            "-ar", str(request.sample_rate or 44100),
            "-b:a", f"{request.bitrate or 192}k",
            "-acodec", "libmp3lame",
            "-y",
            str(output_path),
        ]

        logger.info(f"Running audio mix command")

        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        try:
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(),
                timeout=MIX_TIMEOUT_SECONDS,
            )
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            raise TimeoutError(f"FFmpeg timeout after {MIX_TIMEOUT_SECONDS}s")

        if proc.returncode != 0:
            error_msg = stderr.decode("utf-8", errors="ignore")
            logger.error(f"Audio mix failed: {error_msg[:500]}")
            return False

        return True

    async def mix_audio(self, request: pb2.MixRequest) -> pb2.MixResponse:
        format_value = request.output_format if request.output_format is not None else 0
        is_video = format_value == 1

        project_id = request.project_id or uuid.uuid4().hex

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmpdir_path = Path(tmpdir)
                mixed_audio_path = tmpdir_path / "mixed_audio.mp3"

                logger.info(f"[{project_id}] Phase 1: Mixing audio...")
                audio_success = await self._mix_audio_only(request, mixed_audio_path)
                if not audio_success:
                    return pb2.MixResponse(
                        status="failed",
                        error_message="Audio mixing failed",
                        output_format="mp4" if is_video else "mp3",
                    )

                if not is_video:
                    final_output = OUTPUT_DIR / f"{project_id}.mp3"
                    import shutil
                    shutil.copy2(mixed_audio_path, final_output)

                    download_url = f"{DOWNLOAD_BASE_URL}/{project_id}.mp3"
                    return pb2.MixResponse(
                        status="success",
                        output_path=str(final_output),
                        download_url=download_url,
                        output_format="mp3",
                    )

                logger.info(f"[{project_id}] Phase 2: Rendering video with subtitles...")
                has_subtitles = request.subtitles and len(request.subtitles) > 0

                video_response = await self.video_renderer.render_video_with_subtitles(
                    request,
                    mixed_audio_path,
                )

                return video_response

        except Exception as e:
            logger.exception(f"[{project_id}] Processing failed")
            return pb2.MixResponse(
                status="failed",
                error_message=str(e),
                output_format="mp4" if is_video else "mp3",
            )
