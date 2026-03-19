#!/bin/bash
# ============================================================
# 生产环境启动脚本
# Production Environment Startup Script
# ============================================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目根目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}      Idea Searcher - 生产环境启动脚本${NC}"
echo -e "${BLUE}============================================================${NC}"

# 获取本机内网 IP
get_local_ip() {
    local ip=""
    if command -v hostname &> /dev/null; then
        ip=$(hostname -I 2>/dev/null | awk '{print $1}')
    fi
    if [ -z "$ip" ] && command -v ip &> /dev/null; then
        ip=$(ip route get 1 2>/dev/null | awk '{print $7}' | head -1)
    fi
    if [ -z "$ip" ]; then
        ip="127.0.0.1"
    fi
    echo "$ip"
}

SERVER_IP=$(get_local_ip)
BACKEND_PORT=${BACKEND_PORT:-5000}
FRONTEND_PORT=${FRONTEND_PORT:-8080}

echo -e "${GREEN}服务器内网 IP: ${SERVER_IP}${NC}"
echo -e "${GREEN}后端端口: ${BACKEND_PORT}${NC}"
echo -e "${GREEN}前端端口: ${FRONTEND_PORT}${NC}"
echo ""

# 进入项目目录
cd "$PROJECT_DIR"

# 创建生产环境配置
echo -e "${YELLOW}创建生产环境配置...${NC}"
cat > .env.production.local << EOF
# 自动生成的生产环境配置 - $(date)
VITE_API_BASE_URL=http://${SERVER_IP}:${BACKEND_PORT}
VITE_BASE_PATH=/
EOF

echo -e "${GREEN}✓ 环境配置已创建${NC}"
echo ""

# 检查并构建前端
echo -e "${YELLOW}构建前端...${NC}"
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}安装前端依赖...${NC}"
    npm install
fi

# 构建前端
npm run build

if [ ! -d "dist" ]; then
    echo -e "${RED}✗ 前端构建失败${NC}"
    exit 1
fi
echo -e "${GREEN}✓ 前端构建完成${NC}"
echo ""

echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}启动生产服务...${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# 启动后端（后台运行）
echo -e "${YELLOW}启动后端服务...${NC}"
python3 backend.py --host 0.0.0.0 --port $BACKEND_PORT &
BACKEND_PID=$!
echo -e "${GREEN}✓ 后端已启动 (PID: $BACKEND_PID)${NC}"

# 等待后端启动
sleep 3

# 检查后端是否成功启动
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo -e "${RED}✗ 后端启动失败${NC}"
    exit 1
fi

echo ""
echo -e "${GREEN}============================================================${NC}"
echo -e "${GREEN}生产环境已启动！${NC}"
echo -e "${GREEN}============================================================${NC}"
echo ""
echo -e "${BLUE}访问地址:${NC}"
echo -e "  前端页面: ${GREEN}http://${SERVER_IP}:${FRONTEND_PORT}${NC}"
echo -e "  后端 API: ${GREEN}http://${SERVER_IP}:${BACKEND_PORT}${NC}"
echo -e "  API 文档: ${GREEN}http://${SERVER_IP}:${BACKEND_PORT}/docs${NC}"
echo ""
echo -e "${YELLOW}按 Ctrl+C 停止所有服务${NC}"
echo ""

# 清理函数
cleanup() {
    echo ""
    echo -e "${YELLOW}正在停止服务...${NC}"
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    echo -e "${GREEN}✓ 服务已停止${NC}"
    exit 0
}

# 捕获退出信号
trap cleanup SIGINT SIGTERM

# 启动静态文件服务器
echo -e "${YELLOW}启动前端静态服务...${NC}"

# 检查是否有 serve 命令，没有则使用 Python
if command -v npx &> /dev/null; then
    cd dist
    npx serve -s . -l $FRONTEND_PORT &
    FRONTEND_PID=$!
    cd ..
else
    cd dist
    python3 -m http.server $FRONTEND_PORT --bind 0.0.0.0 &
    FRONTEND_PID=$!
    cd ..
fi

echo -e "${GREEN}✓ 前端静态服务已启动 (PID: $FRONTEND_PID)${NC}"
echo ""

# 保持脚本运行
echo -e "${GREEN}服务正在运行中...${NC}"
wait


