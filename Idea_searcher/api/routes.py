#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
API 路由定义
"""

import asyncio
import os
import json
import time
import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from .schemas import (
    SearchRequest,
    SearchResponse,
    SimilarRequest,
    SimilarResponse,
    GenerateAnswerRequest,
    GenerateAnswerResponse,
    FeedbackRequest,
    FeedbackResponse,
)
from .services import search_api_async
from utils import generate_answer_from_papers

logger = logging.getLogger(__name__)

try:
    from utils.cache import get_answer_cache, set_answer_cache
    CACHE_AVAILABLE = True
except ImportError:
    CACHE_AVAILABLE = False

# 由 backend 在启动时注入（callable，返回实例）
_get_searcher = None
_get_thread_pool = None

def get_searcher():
    if _get_searcher is None:
        raise RuntimeError("检索器未初始化")
    return _get_searcher()

def get_thread_pool():
    if _get_thread_pool is None:
        raise RuntimeError("线程池未配置")
    return _get_thread_pool()

router = APIRouter()


@router.get("/")
async def root():
    return {
        "name": "Idea Searcher API",
        "version": "1.0.0",
        "description": "混合检索API：ES 关键词检索 + Milvus 向量检索 + Reranker",
        "endpoints": {
            "/search": "POST - 执行搜索",
            "/generate_answer": "POST - 根据检索结果生成回答",
            "/similar": "POST - 获取相似论文",
            "/health": "GET - 健康检查",
            "/stats": "GET - 获取统计信息",
        },
    }


@router.get("/health")
async def health_check():
    try:
        searcher = get_searcher()
        return {
            "status": "healthy",
            "es_connected": searcher._es_connected,
            "milvus_connected": searcher._milvus_connected,
            "milvus_loaded": searcher.milvus_collection is not None,
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"服务不可用: {str(e)}")


@router.get("/stats")
async def get_stats():
    try:
        searcher = get_searcher()
        return searcher.get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@router.post("/search", response_model=SearchResponse)
async def search_endpoint(request: SearchRequest):
    request_start = time.time()
    try:
        searcher = get_searcher()
        if not request.query or not request.query.strip():
            return {
                "papers": [],
                "stats": {"totalPapers": 0, "yearDistribution": []},
                "pagination": {
                    "page": 1,
                    "pageSize": request.page_size,
                    "totalItems": 0,
                    "totalPages": 0,
                },
            }

        page = max(1, request.page)
        page_size = max(1, min(100, request.page_size))
        top_k = max(page_size, request.top_k)

        result = await search_api_async(
            query_text=request.query.strip(),
            searcher=searcher,
            top_k=top_k,
        )

        all_papers = result.get("papers", [])
        total_items = len(all_papers)
        total_pages = (total_items + page_size - 1) // page_size if total_items > 0 else 0
        page = min(page, total_pages) if total_pages > 0 else 1

        start_idx = (page - 1) * page_size
        end_idx = min(start_idx + page_size, total_items)
        paged_papers = all_papers[start_idx:end_idx]

        result["papers"] = paged_papers
        result["stats"]["totalPapers"] = total_items
        result["pagination"] = {
            "page": page,
            "pageSize": page_size,
            "totalItems": total_items,
            "totalPages": total_pages,
        }

        logger.info(f"[API] 搜索完成，耗时 {(time.time()-request_start)*1000:.1f}ms")
        return result
    except Exception as e:
        logger.error(f"搜索失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


@router.post("/generate_answer", response_model=GenerateAnswerResponse)
async def generate_answer_endpoint(request: GenerateAnswerRequest):
    try:
        searcher = get_searcher()
        if not request.query or not request.query.strip():
            return {"answer": "Please provide a valid query.", "papers_used": 0}

        if CACHE_AVAILABLE:
            try:
                cached = await get_answer_cache(request.query.strip())
                if cached:
                    logger.info(f"[缓存] 命中回答: {request.query[:50]}...")
                    return cached
            except Exception as e:
                logger.warning(f"读取回答缓存失败: {str(e)}")

        client = getattr(searcher, "client", None)
        pool = get_thread_pool()
        loop = asyncio.get_event_loop()
        answer = await loop.run_in_executor(
            pool,
            lambda: generate_answer_from_papers(
                query=request.query.strip(),
                papers=request.papers,
                client=client,
                min_score=request.min_score,
            ),
        )

        filtered = [p for p in request.papers if p.get("relevanceScore", 0) >= request.min_score]
        papers_used = len(filtered)
        result = {"answer": answer, "papers_used": papers_used}

        if CACHE_AVAILABLE:
            try:
                await set_answer_cache(
                    query=request.query.strip(),
                    answer=answer,
                    papers_used=papers_used,
                    ttl=1800,
                )
            except Exception as e:
                logger.warning(f"设置回答缓存失败: {str(e)}")

        return result
    except Exception as e:
        logger.error(f"生成回答失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"生成回答失败: {str(e)}")


@router.post("/similar", response_model=SimilarResponse)
async def similar_endpoint(request: SimilarRequest):
    request_start = time.time()
    try:
        searcher = get_searcher()
        if not request.paper_id or not request.paper_id.strip():
            return {"papers": [], "sourcePaper": None}

        paper_id = request.paper_id.strip()
        top_k = max(1, min(50, request.top_k))

        source_docs = searcher._fetch_es_docs_by_ids([paper_id])
        source_paper = None
        if source_docs and paper_id in source_docs:
            doc = source_docs[paper_id]
            source_paper = {
                "id": paper_id,
                "title": doc.get("title", ""),
                "abstract": doc.get("abstract", ""),
                "authors": doc.get("authors", []),
                "year": doc.get("year"),
                "journal": doc.get("pub_name", ""),
            }

        similar_papers = await searcher.find_similar_papers_async(
            paper_id=paper_id,
            top_k=top_k,
            exclude_self=True,
        )

        logger.info(f"[API] 相似论文完成，耗时 {(time.time()-request_start)*1000:.1f}ms")
        return {"papers": similar_papers, "sourcePaper": source_paper}
    except Exception as e:
        logger.error(f"相似论文失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"查找相似论文失败: {str(e)}")


@router.post("/feedback", response_model=FeedbackResponse)
async def feedback_endpoint(request: FeedbackRequest):
    try:
        if request.label not in [-1, 0, 1, 2]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid label: {request.label}. Must be one of [-1, 0, 1, 2]",
            )
        if request.label == 0:
            return {"success": True, "message": "Label 0 (未判断) 不需要保存"}

        feedback_data = {
            "query": request.query.strip(),
            "paper_id": request.paper_id.strip(),
            "label": request.label,
            "timestamp": time.time(),
        }

        os.makedirs("feedback", exist_ok=True)
        date_str = datetime.now().strftime("%Y%m%d")
        feedback_file = os.path.join("feedback", f"feedback_{date_str}.jsonl")

        with open(feedback_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(feedback_data, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())

        logger.info(f"[反馈] 已保存: paper_id={request.paper_id}, label={request.label}")
        return {"success": True, "message": f"反馈已保存到 {feedback_file}"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"保存反馈失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"保存反馈失败: {str(e)}")
