#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Idea Searcher 后端入口
混合检索 API：ES 关键词检索 + Milvus 向量检索 + Reranker
"""

import os
import json
import logging
from typing import Optional
from concurrent.futures import ThreadPoolExecutor

# 日志配置（需在其他导入前）
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/search_hybrid.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

# 全局线程池
_thread_pool = ThreadPoolExecutor(max_workers=8, thread_name_prefix="async_search_")

# 缓存模块
try:
    from utils.cache import (
        init_cache,
        close_cache,
        CACHE_BACKEND_MEMORY,
        CACHE_BACKEND_SQLITE,
        CACHE_BACKEND_REDIS,
    )
    CACHE_AVAILABLE = True
except ImportError:
    CACHE_AVAILABLE = False
    logger.warning("缓存模块不可用")

# FastAPI
try:
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False

from config.constants import get_api_key
from core.searchers.hybrid_searcher import HybridSearcher
from api import routes as api_routes

# 全局检索器
_global_searcher: Optional[HybridSearcher] = None


def get_global_searcher() -> HybridSearcher:
    if _global_searcher is None:
        raise RuntimeError("检索器未初始化，请先调用 initialize_searcher()")
    return _global_searcher


def initialize_searcher(
    es_host: str = "localhost",
    es_port: int = 9200,
    es_index_name: str = "idea_searcher.youqi_rag.20250411",
    milvus_host: str = "localhost",
    milvus_port: str = "19530",
    milvus_collection_name: str = "idea_searcher_youqi",
    milvus_dimension: int = 768,
    api_base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    embed_model: str = "qwen3-embedding:4b",
    reranker_base_url: Optional[str] = None,
    reranker_api_key: Optional[str] = None,
    reranker_model: str = "OpenSciLM/OpenScholar_Reranker",
    reranker_top_n: int = 10,
) -> None:
    global _global_searcher

    es_host = os.environ.get("ES_HOST", es_host)
    es_port = int(os.environ.get("ES_PORT", es_port))
    es_index_name = os.environ.get("ES_INDEX_NAME", es_index_name)
    milvus_host = os.environ.get("MILVUS_HOST", milvus_host)
    milvus_port = os.environ.get("MILVUS_PORT", milvus_port)
    milvus_collection_name = os.environ.get("MILVUS_COLLECTION_NAME", milvus_collection_name)
    milvus_dimension = int(os.environ.get("MILVUS_DIMENSION", milvus_dimension))
    api_base_url = os.environ.get("API_BASE_URL", api_base_url)
    api_key = api_key or get_api_key("API_KEY", "向量化API密钥")
    embed_model = os.environ.get("EMBED_MODEL", embed_model)
    reranker_base_url = os.environ.get("RERANKER_BASE_URL", reranker_base_url)
    reranker_api_key = reranker_api_key or get_api_key(
        "RERANKER_API_KEY",
        "Reranker API密钥",
        fallback_env_vars=["YOUR_API_KEY"],
    )
    reranker_model = os.environ.get("RERANKER_MODEL", reranker_model)
    reranker_top_n = int(os.environ.get("RERANKER_TOP_N", reranker_top_n))

    logger.info("=" * 80)
    logger.info("初始化混合检索器：ES + Milvus + Reranker")
    logger.info("=" * 80)

    _global_searcher = HybridSearcher(
        es_host=es_host,
        es_port=es_port,
        es_index_name=es_index_name,
        milvus_host=milvus_host,
        milvus_port=milvus_port,
        milvus_collection_name=milvus_collection_name,
        milvus_dimension=milvus_dimension,
        api_base_url=api_base_url,
        api_key=api_key,
        embed_model=embed_model,
        reranker_base_url=reranker_base_url,
        reranker_api_key=reranker_api_key,
        reranker_model=reranker_model,
        reranker_top_n=reranker_top_n,
    )
    _global_searcher.connect_all()
    logger.info("✓ 检索器初始化完成")
    logger.info("✓ 服务已就绪")


if FASTAPI_AVAILABLE:
    app = FastAPI(
        title="Idea Searcher API",
        description="混合检索API：ES 关键词检索 + Milvus 向量检索 + Reranker",
        version="1.0.0",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    api_routes._get_searcher = get_global_searcher
    api_routes._get_thread_pool = lambda: _thread_pool
    app.include_router(api_routes.router)

    @app.on_event("startup")
    async def startup_event():
        global _global_searcher
        if _global_searcher is None:
            try:
                initialize_searcher()
            except Exception as e:
                logger.error(f"启动时初始化检索器失败: {str(e)}")
                raise
        if CACHE_AVAILABLE:
            try:
                cache_backend = os.getenv("CACHE_BACKEND", "auto")
                if cache_backend == "sqlite":
                    await init_cache(
                        CACHE_BACKEND_SQLITE,
                        db_path=os.getenv("CACHE_DB_PATH", "cache.db"),
                        max_size_mb=float(os.getenv("CACHE_MAX_SIZE_MB", "64.0")),
                    )
                elif cache_backend == "redis":
                    await init_cache(
                        CACHE_BACKEND_REDIS,
                        host=os.getenv("REDIS_HOST", "localhost"),
                        port=int(os.getenv("REDIS_PORT", "6379")),
                        db=int(os.getenv("REDIS_DB", "0")),
                        password=os.getenv("REDIS_PASSWORD") or None,
                    )
                elif cache_backend == "memory":
                    await init_cache(CACHE_BACKEND_MEMORY)
                else:
                    await init_cache()
            except Exception as e:
                logger.warning(f"缓存初始化失败: {str(e)}")

    @app.on_event("shutdown")
    async def shutdown_event():
        global _global_searcher
        if _global_searcher is not None:
            try:
                _global_searcher.disconnect_all()
                logger.info("✓ 已断开所有连接")
            except Exception as e:
                logger.warning(f"关闭连接时出现警告: {str(e)}")
        if CACHE_AVAILABLE:
            try:
                await close_cache()
            except Exception as e:
                logger.warning(f"关闭缓存时出现警告: {str(e)}")
else:
    app = None


def main():
    """入口：命令行模式或启动服务器"""
    import argparse

    parser = argparse.ArgumentParser(description="Idea Searcher：ES + Milvus + Reranker")
    parser.add_argument("--query_text", type=str, help="查询文本（命令行模式）")
    parser.add_argument("--top_k", type=int, default=20, help="返回数量")
    parser.add_argument("--es_host", type=str, default="localhost")
    parser.add_argument("--es_port", type=int, default=9200)
    parser.add_argument("--es_index_name", type=str, default="idea_searcher.youqi.20251113")
    parser.add_argument("--milvus_host", type=str, default="localhost")
    parser.add_argument("--milvus_port", type=str, default="19530")
    parser.add_argument("--milvus_collection_name", type=str, default="idea_searcher_youqi")
    parser.add_argument("--milvus_dimension", type=int, default=768)
    parser.add_argument("--api_base_url", type=str, required=True, help="向量化 API URL")
    parser.add_argument("--api_key", type=str, default=None)
    parser.add_argument("--embed_model", type=str, default="qwen3-embedding:4b")
    parser.add_argument("--reranker_base_url", type=str, required=True)
    parser.add_argument("--reranker_api_key", type=str, default=None)
    parser.add_argument("--reranker_model", type=str, default="OpenSciLM/OpenScholar_Reranker")
    parser.add_argument("--reranker_top_n", type=int, default=10)
    parser.add_argument("--host", type=str, default="0.0.0.0")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--reload", action="store_true")

    args = parser.parse_args()

    if args.query_text:
        # 命令行检索模式
        logger.info("混合检索API（命令行模式）")
        searcher = HybridSearcher(
            es_host=args.es_host,
            es_port=args.es_port,
            es_index_name=args.es_index_name,
            milvus_host=args.milvus_host,
            milvus_port=args.milvus_port,
            milvus_collection_name=args.milvus_collection_name,
            milvus_dimension=args.milvus_dimension,
            api_base_url=args.api_base_url,
            api_key=args.api_key,
            embed_model=args.embed_model,
            reranker_base_url=args.reranker_base_url,
            reranker_api_key=args.reranker_api_key,
            reranker_model=args.reranker_model,
            reranker_top_n=args.reranker_top_n,
        )
        try:
            searcher.connect_all()
            from api.services import search_api
            result = search_api(args.query_text, searcher, top_k=args.top_k)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            logger.error(f"检索失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return 1
        finally:
            searcher.disconnect_all()
        return 0

    # 启动 FastAPI 服务器
    if not FASTAPI_AVAILABLE:
        logger.error("请安装: pip install fastapi uvicorn")
        return 1

    import uvicorn
    global _global_searcher
    if _global_searcher is None:
        try:
            initialize_searcher(
                es_host=args.es_host,
                es_port=args.es_port,
                es_index_name=args.es_index_name,
                milvus_host=args.milvus_host,
                milvus_port=args.milvus_port,
                milvus_collection_name=args.milvus_collection_name,
                milvus_dimension=args.milvus_dimension,
                api_base_url=args.api_base_url,
                api_key=args.api_key,
                embed_model=args.embed_model,
                reranker_base_url=args.reranker_base_url,
                reranker_api_key=args.reranker_api_key,
                reranker_model=args.reranker_model,
                reranker_top_n=args.reranker_top_n,
            )
        except Exception as e:
            logger.error(f"初始化失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return 1

    logger.info("=" * 80)
    logger.info(f"启动 FastAPI: http://{args.host}:{args.port}")
    logger.info(f"API 文档: http://{args.host}:{args.port}/docs")
    logger.info("=" * 80)
    uvicorn.run(app, host=args.host, port=args.port, reload=args.reload)
    return 0


if __name__ == "__main__":
    exit(main())
