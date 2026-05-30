#!/bin/bash
cd "$(dirname "$0")"
mkdir -p ./src/proto

npx grpc_tools_node_protoc \
    --js_out=import_style=commonjs,binary:./src/proto \
    --grpc_out=grpc_js:./src/proto \
    --plugin=protoc-gen-grpc=./node_modules/.bin/grpc_tools_node_protoc_plugin \
    -I../proto \
    ../proto/audio_mixer.proto

echo "Proto files generated for Node.js successfully."
