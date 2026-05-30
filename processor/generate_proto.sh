#!/bin/bash
cd "$(dirname "$0")"
python -m grpc_tools.protoc \
    -I../proto \
    --python_out=./src \
    --grpc_python_out=./src \
    --pyi_out=./src \
    ../proto/audio_mixer.proto

echo "Proto files generated successfully."
