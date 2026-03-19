#!/bin/bash
# ============================================================
# 检查服务状态脚本
# Check Service Status Script
# ============================================================

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}      Idea Searcher - 服务状态检查${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# 获取本机 IP
get_local_ip() {
    local ip=""
    if command -v hostname &> /dev/null; then
        ip=$(hostname -I 2>/dev/null | awk '{print $1}')
    fi
    if [ -z "$ip" ]; then
        ip="127.0.0.1"
    fi
    echo "$ip"
}

SERVER_IP=$(get_local_ip)
echo -e "${BLUE}服务器 IP: ${SERVER_IP}${NC}"
echo ""

# 检查后端
echo -e "${YELLOW}检查后端服务 (端口 5000)...${NC}"
if curl -s "http://127.0.0.1:5000/health" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ 后端运行中${NC}"
    echo -e "  访问地址: http://${SERVER_IP}:5000"
    echo -e "  API 文档: http://${SERVER_IP}:5000/docs"
else
    echo -e "${RED}✗ 后端未运行${NC}"
fi
echo ""

# 检查前端开发服务
echo -e "${YELLOW}检查前端开发服务 (端口 3000)...${NC}"
if curl -s "http://127.0.0.1:3000" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ 前端开发服务运行中${NC}"
    echo -e "  访问地址: http://${SERVER_IP}:3000"
else
    echo -e "${YELLOW}○ 前端开发服务未运行${NC}"
fi
echo ""

# 检查前端生产服务
echo -e "${YELLOW}检查前端生产服务 (端口 8080)...${NC}"
if curl -s "http://127.0.0.1:8080" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ 前端生产服务运行中${NC}"
    echo -e "  访问地址: http://${SERVER_IP}:8080"
else
    echo -e "${YELLOW}○ 前端生产服务未运行${NC}"
fi
echo ""

# 检查 Elasticsearch
echo -e "${YELLOW}检查 Elasticsearch (端口 9200)...${NC}"
if curl -s "http://127.0.0.1:9200" > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Elasticsearch 运行中${NC}"
else
    echo -e "${RED}✗ Elasticsearch 未运行${NC}"
fi
echo ""

# 检查 Milvus
echo -e "${YELLOW}检查 Milvus (端口 19530)...${NC}"
if nc -z 127.0.0.1 19530 2>/dev/null; then
    echo -e "${GREEN}✓ Milvus 运行中${NC}"
else
    echo -e "${RED}✗ Milvus 未运行${NC}"
fi
echo ""

echo -e "${BLUE}============================================================${NC}"


