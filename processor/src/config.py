import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

GRPC_HOST = os.getenv("GRPC_HOST", "0.0.0.0")
GRPC_PORT = int(os.getenv("GRPC_PORT", "50051"))
FFMPEG_PATH = os.getenv("FFMPEG_PATH", "ffmpeg")
AUDIO_UPLOADS_DIR = Path(os.getenv("AUDIO_UPLOADS_DIR", BASE_DIR / "audio_uploads")).resolve()
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", BASE_DIR / "output")).resolve()
DOWNLOAD_BASE_URL = os.getenv("DOWNLOAD_BASE_URL", "http://localhost:3001/api/downloads")

MAX_CONCURRENT_MIXES = int(os.getenv("MAX_CONCURRENT_MIXES", "2"))
MAX_QUEUE_SIZE = int(os.getenv("MAX_QUEUE_SIZE", "4"))
MIX_TIMEOUT_SECONDS = int(os.getenv("MIX_TIMEOUT_SECONDS", "120"))

AUDIO_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
