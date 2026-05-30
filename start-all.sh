#!/bin/bash

echo "========================================"
echo "🎛️  多轨音频剪辑系统 - 一键启动脚本"
echo "========================================"

PROJECT_ROOT=$(cd "$(dirname "$0")" && pwd)

echo "📦 安装依赖中..."

echo "--- Python Processor ---"
cd "$PROJECT_ROOT/processor"
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt
./generate_proto.sh

echo "--- Node.js Gateway ---"
cd "$PROJECT_ROOT/gateway"
npm install

echo "--- Vue3 Frontend ---"
cd "$PROJECT_ROOT/frontend"
npm install

echo ""
echo "✅ 依赖安装完成！"
echo ""
echo "请按以下顺序启动服务："
echo ""
echo "1️⃣  终端 1 - Python 处理模块:"
echo "   cd $PROJECT_ROOT/processor"
echo "   source venv/bin/activate"
echo "   python -m src.server"
echo ""
echo "2️⃣  终端 2 - Node.js 业务网关:"
echo "   cd $PROJECT_ROOT/gateway"
echo "   npm run dev"
echo ""
echo "3️⃣  终端 3 - Vue3 前端:"
echo "   cd $PROJECT_ROOT/frontend"
echo "   npm run dev"
echo ""
echo "然后在浏览器访问: http://localhost:5173"
