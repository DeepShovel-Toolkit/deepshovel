#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Reranker 服务
使用 Cohere 兼容 API 对检索结果进行二次排序
"""

import logging
from typing import List, Dict, Optional, Any

from config.constants import (
    DEFAULT_RERANKER_MAX_TOKENS,
    DEFAULT_RERANKER_QUERY_RESERVED,
    DEFAULT_RERANKER_SAFETY_MARGIN,
    DEFAULT_RERANKER_DOC_FALLBACK,
    get_api_key,
)
from utils.text_utils import truncate_text_for_reranker, estimate_token_length

logger = logging.getLogger(__name__)

try:
    import cohere
    COHERE_AVAILABLE = True
except ImportError:
    COHERE_AVAILABLE = False


class RerankerService:
    """
    Reranker 服务

    使用 Cohere 兼容 API 对文档进行相关性重排序
    """

    def __init__(
        self,
        base_url: str,
        api_key: Optional[str] = None,
        model: str = "OpenSciLM/OpenScholar_Reranker",
        top_n: int = 10,
    ):
        self.model = model
        self.top_n = top_n
        self.client = None

        if not COHERE_AVAILABLE:
            logger.warning("Cohere SDK 不可用，Reranker 将不可用")
            return

        if not api_key:
            api_key = get_api_key(
                "RERANKER_API_KEY",
                "Reranker API密钥",
                fallback_env_vars=["YOUR_API_KEY"],
            )

        if base_url and api_key:
            try:
                base_url = base_url.rstrip("/")
                self.client = cohere.Client(base_url=base_url, api_key=api_key)
                logger.info(f"✓ Reranker 服务初始化成功: {base_url}")
            except Exception as e:
                logger.error(f"Reranker 服务初始化失败: {str(e)}")

    def rerank(
        self,
        query_text: str,
        results: List[Dict],
        top_n: Optional[int] = None,
    ) -> List[Dict]:
        """
        对结果进行 Reranker 二次排序

        Args:
            query_text: 查询文本
            results: 要 rerank 的结果列表（每个需含 title, abstract）
            top_n: 返回的 top_n 条（None 则使用 self.top_n）

        Returns:
            Reranker 排序后的结果列表
        """
        if not self.client or not results:
            return results

        documents = []
        valid_indices = []
        skipped_count = 0

        for idx, result in enumerate(results):
            title = result.get("title") or ""
            abstract = result.get("abstract") or ""
            text = f"{title}\n\n{abstract}".strip()

            if not text or len(text) < 10:
                result["rerank_score"] = -999.0
                result["rerank_skipped"] = True
                skipped_count += 1
                continue

            truncated_text = truncate_text_for_reranker(
                query_text,
                text,
                DEFAULT_RERANKER_MAX_TOKENS,
                DEFAULT_RERANKER_QUERY_RESERVED,
            )

            if not truncated_text or len(truncated_text) < 10:
                result["rerank_score"] = -999.0
                result["rerank_skipped"] = True
                skipped_count += 1
                continue

            documents.append(truncated_text)
            valid_indices.append(idx)

        if skipped_count > 0:
            logger.warning(
                f"共有 {skipped_count}/{len(results)} 个文档因文本不足被跳过 Reranker"
            )

        if not documents:
            logger.error("所有文档都没有有效文本，无法执行 Reranker")
            return results

        top_n = top_n if top_n is not None else self.top_n
        top_n = min(top_n, len(documents))

        try:
            resp = self.client.rerank(
                model=self.model,
                query=query_text,
                documents=documents,
                top_n=top_n,
            )
        except Exception as e:
            logger.error(f"Reranker 调用失败: {str(e)}")
            return results

        reranked = []
        for item in resp.results:
            doc_idx = item.index
            if doc_idx < 0 or doc_idx >= len(valid_indices):
                continue
            original_idx = valid_indices[doc_idx]
            results[original_idx]["rerank_score"] = item.relevance_score
            results[original_idx]["rerank_skipped"] = False
            reranked.append(results[original_idx])

        skipped_results = [r for r in results if r.get("rerank_skipped", False)]
        if skipped_results:
            skipped_sorted = sorted(
                skipped_results,
                key=lambda x: x.get("es_score", 0.0),
                reverse=True,
            )
            reranked.extend(skipped_sorted)

        return reranked
