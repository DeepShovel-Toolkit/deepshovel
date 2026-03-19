#!/bin/bash
# ============================================================
# 停止所有服务脚本
# Stop All Services Script
# ============================================================

echo "正在停止 Idea Searcher 服务..."

# 停止后端 (FastAPI/Uvicorn)
echo "停止后端服务..."
pkill -f "python.*backend.py" 2>/dev/null || true
pkill -f "uvicorn" 2>/dev/null || true

# 停止前端开发服务器
echo "停止前端开发服务..."
pkill -f "vite" 2>/dev/null || true

# 停止前端生产服务
echo "停止前端生产服务..."
pkill -f "serve.*dist" 2>/dev/null || true
pkill -f "http.server.*8080" 2>/dev/null || true

echo "✓ 所有服务已停止"


