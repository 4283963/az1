import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    import audio_mixer_pb2
    import audio_mixer_pb2_grpc
except ImportError:
    pass
