import asyncio
import tempfile
from pathlib import Path
from typing import List, Tuple
import logging

from PIL import Image, ImageDraw, ImageFont

import audio_mixer_pb2 as pb2
from .config import FFMPEG_PATH, OUTPUT_DIR, DOWNLOAD_BASE_URL, AUDIO_UPLOADS_DIR

logger = logging.getLogger(__name__)


class VideoRenderer:
    def __init__(self):
        self.ffmpeg_path = FFMPEG_PATH

    def _get_video_background_color(self, style: pb2.VideoStyle) -> str:
        colors = [
            "#1a1a2e",
            "#16213e",
            "#0f3460",
            "#1a1a2e",
        ]
        return colors[style % len(colors)]

    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def _create_subtitle_image(
        self,
        text: str,
        video_width: int,
        video_height: int,
        output_path: Path,
    ) -> None:
        font_size = min(56, int(video_height / 10))
        margin_v = int(video_height * 0.15)

        img = Image.new("RGBA", (video_width, video_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        try:
            font = ImageFont.truetype(
                "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                font_size
            )
        except:
            font = ImageFont.load_default()

        text_bbox = draw.textbbox((0, 0), text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]

        x = (video_width - text_width) // 2
        y = (video_height - text_height) // 2 + margin_v

        box_padding = 20
        draw.rounded_rectangle(
            [
                x - box_padding,
                y - box_padding,
                x + text_width + box_padding,
                y + text_height + box_padding,
            ],
            radius=12,
            fill=(0, 0, 0, 180),
        )

        for dx, dy in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
            draw.text((x + dx, y + dy), text, font=font, fill=(0, 0, 0, 255))

        draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))

        img.save(output_path, "PNG")

    async def render_video_with_subtitles(
        self,
        request: pb2.MixRequest,
        audio_file_path: Path,
    ) -> pb2.MixResponse:
        project_id = request.project_id or "untitled"
        output_filename = f"{project_id}.mp4"
        output_path = OUTPUT_DIR / output_filename

        video_config = request.video_config
        width = 1080
        height = 1920
        fps = 30
        style = pb2.AURORA

        if video_config:
            if video_config.width:
                width = video_config.width
            if video_config.height:
                height = video_config.height
            if video_config.fps:
                fps = video_config.fps
            if video_config.style is not None:
                style = video_config.style

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmpdir_path = Path(tmpdir)
                bg_color = self._get_video_background_color(style)
                bg_filter = f"color=c={bg_color}:s={width}x{height}:d={request.total_duration}:r={fps}"

                cmd = [
                    self.ffmpeg_path,
                    "-y",
                    "-f", "lavfi",
                    "-i", bg_filter,
                    "-i", str(audio_file_path),
                    "-t", str(request.total_duration),
                ]

                overlay_filters = []
                input_index = 2

                if request.subtitles and len(request.subtitles) > 0:
                    for i, sub in enumerate(request.subtitles):
                        img_path = tmpdir_path / f"sub_{i}.png"
                        self._create_subtitle_image(sub.text, width, height, img_path)

                        cmd.extend(["-i", str(img_path)])

                        if i == 0:
                            overlay = f"[0:v][{input_index}:v]overlay=0:0:enable='between(t,{sub.start_time},{sub.end_time})'[v1]"
                        else:
                            overlay = f"[v{i}][{input_index}:v]overlay=0:0:enable='between(t,{sub.start_time},{sub.end_time})'[v{i+1}]"

                        overlay_filters.append(overlay)
                        input_index += 1

                    cmd.extend([
                        "-filter_complex",
                        ";".join(overlay_filters),
                        "-map", f"[v{len(request.subtitles)}]",
                    ])
                else:
                    cmd.extend(["-map", "0:v"])

                cmd.extend([
                    "-map", "1:a",
                    "-c:v", "libx264",
                    "-preset", "fast",
                    "-crf", "28",
                    "-pix_fmt", "yuv420p",
                    "-c:a", "aac",
                    "-b:a", "192k",
                    "-shortest",
                    str(output_path),
                ])

                logger.info(f"Running FFmpeg video render for project: {project_id}, subtitles: {len(request.subtitles) if request.subtitles else 0}")

                proc = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )

                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(),
                    timeout=300,
                )

                if proc.returncode != 0:
                    error_msg = stderr.decode("utf-8", errors="ignore")
                    logger.error(f"FFmpeg video render failed: {error_msg[:1000]}")
                    return pb2.MixResponse(
                        status="failed",
                        error_message=f"Video render failed: {error_msg[:500]}",
                        output_format="mp4",
                    )

                download_url = f"{DOWNLOAD_BASE_URL}/{output_filename}"

                logger.info(f"Video render completed: {output_path}")

                return pb2.MixResponse(
                    status="success",
                    output_path=str(output_path),
                    download_url=download_url,
                    output_format="mp4",
                )

        except asyncio.TimeoutError:
            logger.error(f"Video render timeout for {project_id}")
            return pb2.MixResponse(
                status="failed",
                error_message="Video render timeout",
                output_format="mp4",
            )
        except Exception as e:
            logger.exception(f"Video render error for {project_id}")
            return pb2.MixResponse(
                status="failed",
                error_message=str(e),
                output_format="mp4",
            )
