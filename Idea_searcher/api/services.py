#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
搜索 API 服务层
包含 search_api、search_api_async，负责翻译、检索、结果格式化
"""

import asyncio
import logging
from typing import Dict
from concurrent.futures import ThreadPoolExecutor

from config.constants import DEFAULT_RERANKER_SCORE_THRESHOLD
from utils import (
    contains_chinese,
    clean_abstract,
    clean_keyword,
    clean_keywords,
    translate_chinese_to_english,
)
from core.searchers.hybrid_searcher import HybridSearcher

logger = logging.getLogger(__name__)

_thread_pool = ThreadPoolExecutor(max_workers=8, thread_name_prefix="api_search_")

try:
    from utils.cache import (
        get_cache,
        set_cache,
        generate_cache_key,
        get_answer_cache,
        set_answer_cache,
    )
    CACHE_AVAILABLE = True
except ImportError:
    CACHE_AVAILABLE = False


def _results_to_papers(results, year_count: dict) -> list:
    """将检索结果转换为 API 论文格式"""
    papers = []
    for result in results:
        rerank_score = result.get("rerank_score")
        if rerank_score is not None and rerank_score > DEFAULT_RERANKER_SCORE_THRESHOLD:
            relevance_score = min(100, max(0, int(rerank_score * 100)))
        else:
            es_score = result.get("es_score", 0.0)
            relevance_score = min(100, max(0, int(es_score)))

        year = result.get("year")
        year_int = None
        if year is not None:
            try:
                year_int = int(year) if isinstance(year, (int, float)) else (int(year.strip()) if isinstance(year, str) and year.strip().isdigit() else None)
                if year_int and 1900 < year_int < 2100:
                    year_count[year_int] = year_count.get(year_int, 0) + 1
                else:
                    year_int = None
            except (ValueError, TypeError):
                year_int = None

        authors = result.get("authors", [])
        if not isinstance(authors, list):
            authors = []
        try:
            citation_count = int(result.get("citation", 0) or 0)
        except (ValueError, TypeError):
            citation_count = 0

        keywords_raw = result.get("keywords", [])
        keywords = clean_keywords(keywords_raw)

        papers.append({
            "id": result.get("id", ""),
            "title": result.get("title", ""),
            "authors": authors,
            "year": year_int,
            "journal": result.get("pub_name", ""),
            "abstract": clean_abstract(result.get("abstract", "")),
            "relevanceScore": relevance_score,
            "semanticInsight": "",
            "type": "Journal",
            "doi": result.get("doi", "") or "",
            "citationCount": citation_count,
            "keywords": keywords,
        })
    return papers


def _build_keyword_distribution(papers: list) -> list:
    """构建关键词分布"""
    all_keywords = []
    for p in papers:
        all_keywords.extend(p.get("keywords", []))
    keyword_count = {}
    for kw in all_keywords:
        c = clean_keyword(kw)
        if c:
            kl = c.lower().strip()
            if kl:
                keyword_count[kl] = keyword_count.get(kl, 0) + 1
    return [
        {"keyword": k, "count": c}
        for k, c in sorted(keyword_count.items(), key=lambda x: x[1], reverse=True)[:30]
    ]


def _empty_result(original_query: str = "", translated: str = "", is_translated: bool = False) -> dict:
    base = {
        "papers": [],
        "stats": {"totalPapers": 0, "yearDistribution": []},
    }
    base["queryInfo"] = {
        "originalQuery": original_query,
        "translatedQuery": translated or original_query,
        "isTranslated": is_translated,
    }
    return base


def search_api(
    query_text: str,
    searcher: HybridSearcher,
    top_k: int = 20,
) -> Dict:
    """同步搜索接口"""
    if not query_text or not query_text.strip():
        return _empty_result()

    original_query = query_text.strip()
    search_query = original_query

    if contains_chinese(original_query):
        translation_client = getattr(searcher, "client", None)
        translated_query = translate_chinese_to_english(original_query, client=translation_client)
        if translated_query and translated_query.strip():
            search_query = translated_query.strip()
            logger.info(f"翻译成功: '{search_query}'")
        else:
            logger.warning("翻译失败，使用原始查询")

    results = searcher.hybrid_search(query_text=search_query, top_k=top_k, use_reranker=True)

    if not results:
        return _empty_result(original_query, search_query, original_query != search_query)

    year_count = {}
    papers = _results_to_papers(results, year_count)
    keyword_distribution = _build_keyword_distribution(papers)
    year_distribution = [{"year": y, "count": c} for y, c in sorted(year_count.items())]

    result = {
        "papers": papers,
        "stats": {
            "totalPapers": len(papers),
            "yearDistribution": year_distribution,
            "keywordDistribution": keyword_distribution,
        },
    }
    result["queryInfo"] = {
        "originalQuery": original_query,
        "translatedQuery": search_query,
        "isTranslated": original_query != search_query,
    }
    return result


async def search_api_async(
    query_text: str,
    searcher: HybridSearcher,
    top_k: int = 20,
    use_cache: bool = True,
    cache_ttl: int = 1800,
) -> Dict:
    """异步搜索接口（带缓存）"""
    if not query_text or not query_text.strip():
        return _empty_result()

    cache_key = None
    if use_cache and CACHE_AVAILABLE:
        cache_key = generate_cache_key(query_text.strip(), top_k)
        cached = await get_cache(cache_key)
        if cached:
            logger.info(f"[缓存] 命中: {query_text[:50]}...")
            return cached

    original_query = query_text.strip()
    search_query = original_query

    if contains_chinese(original_query):
        translation_client = getattr(searcher, "client", None)
        loop = asyncio.get_event_loop()
        translated_query = await loop.run_in_executor(
            _thread_pool,
            lambda: translate_chinese_to_english(original_query, client=translation_client),
        )
        if translated_query and translated_query.strip():
            search_query = translated_query.strip()
        else:
            logger.warning("翻译失败，使用原始查询")

    results = await searcher.hybrid_search_async(
        query_text=search_query,
        top_k=top_k,
        use_reranker=True,
    )

    if not results:
        return _empty_result(original_query, search_query, original_query != search_query)

    year_count = {}
    papers = _results_to_papers(results, year_count)
    keyword_distribution = _build_keyword_distribution(papers)
    year_distribution = [{"year": y, "count": c} for y, c in sorted(year_count.items())]

    result = {
        "papers": papers,
        "stats": {
            "totalPapers": len(papers),
            "yearDistribution": year_distribution,
            "keywordDistribution": keyword_distribution,
        },
    }
    result["queryInfo"] = {
        "originalQuery": original_query,
        "translatedQuery": search_query,
        "isTranslated": original_query != search_query,
    }

    if use_cache and CACHE_AVAILABLE and cache_key:
        await set_cache(cache_key, result, cache_ttl)
        logger.info(f"[缓存] 设置: {query_text[:50]}...")

    return result
