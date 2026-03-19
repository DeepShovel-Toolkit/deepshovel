#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
混合检索器
编排 ES 关键词检索 + Milvus 向量检索 + Reranker，实现混合检索流程
"""

import asyncio
import time
import logging
from typing import List, Dict, Tuple, Optional
from concurrent.futures import ThreadPoolExecutor

from elasticsearch import Elasticsearch
from elasticsearch.exceptions import AuthorizationException, NotFoundError

from utils import clean_abstract, clean_keywords, calculate_dynamic_retrieval_topk
from core.milvus_searcher import MilvusSearcher
from core.embedding import EmbeddingService
from core.reranker import RerankerService

logger = logging.getLogger(__name__)

# 全局线程池，用于异步环境中运行同步阻塞代码
_thread_pool = ThreadPoolExecutor(max_workers=8, thread_name_prefix="async_search_")


class HybridSearcher:
    """
    混合检索器：整合 ES 关键词检索和 Milvus 向量检索
    """

    def __init__(
        self,
        es_host: str = "localhost",
        es_port: int = 9200,
        es_index_name: str = "idea_searcher.youqi_rag.20250411",
        es_timeout: int = 30,
        milvus_host: str = "localhost",
        milvus_port: str = "19530",
        milvus_collection_name: str = "idea_searcher_youqi",
        milvus_dimension: int = 768,
        milvus_metric_type: str = "L2",
        milvus_timeout: int = 30,
        api_base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        embed_model: str = "qwen3-embedding:4b",
        reranker_base_url: Optional[str] = None,
        reranker_api_key: Optional[str] = None,
        reranker_model: str = "OpenSciLM/OpenScholar_Reranker",
        reranker_top_n: int = 10,
    ):
        # ES 配置
        self.es_host = es_host
        self.es_port = es_port
        self.es_index_name = es_index_name
        self.es_timeout = es_timeout
        self.es = None
        self._es_connected = False

        # Milvus 配置（使用 MilvusSearcher）
        self._milvus = MilvusSearcher(
            host=milvus_host,
            port=milvus_port,
            collection_name=milvus_collection_name,
            dimension=milvus_dimension,
            metric_type=milvus_metric_type,
            timeout=milvus_timeout,
        )
        self.milvus_collection_name = milvus_collection_name
        self.milvus_dimension = milvus_dimension
        self.milvus_metric_type = milvus_metric_type

        # Embedding 服务
        self._embedding = None
        if api_base_url:
            self._embedding = EmbeddingService(
                api_base_url=api_base_url,
                api_key=api_key,
                embed_model=embed_model,
                dimension=milvus_dimension,
            )
        self.client = self._embedding.client if self._embedding else None

        # Reranker 服务
        self._reranker = None
        if reranker_base_url and reranker_api_key:
            self._reranker = RerankerService(
                base_url=reranker_base_url,
                api_key=reranker_api_key,
                model=reranker_model,
                top_n=reranker_top_n,
            )
        elif reranker_base_url:
            self._reranker = RerankerService(
                base_url=reranker_base_url,
                api_key=None,
                model=reranker_model,
                top_n=reranker_top_n,
            )
        self.reranker_top_n = reranker_top_n

    @property
    def milvus_collection(self):
        """兼容 backend 中对 searcher.milvus_collection 的访问"""
        return self._milvus.collection if self._milvus else None

    @property
    def _milvus_connected(self):
        """兼容 health 检查中的 searcher._milvus_connected"""
        return self._milvus._connected if self._milvus else False

    def connect_es(self) -> None:
        """连接到 Elasticsearch 服务器"""
        try:
            es_url = f"http://{self.es_host}:{self.es_port}"
            logger.info(f"正在连接到 Elasticsearch 服务器: {es_url}...")
            self.es = Elasticsearch(es_url, request_timeout=self.es_timeout)
            if not self.es.ping():
                raise ConnectionError("无法连接到 Elasticsearch 服务器")
            if not self.es.indices.exists(index=self.es_index_name):
                raise ValueError(f"索引 '{self.es_index_name}' 不存在")
            self._es_connected = True
            logger.info(f"✓ 成功连接到 Elasticsearch 服务器: {es_url}")
        except Exception as e:
            self._es_connected = False
            logger.error(f"✗ 连接 Elasticsearch 失败: {str(e)}")
            raise

    def disconnect_es(self) -> None:
        """断开与 Elasticsearch 服务器的连接"""
        try:
            self.es = None
            self._es_connected = False
            logger.info("✓ 已断开与 Elasticsearch 的连接")
        except Exception as e:
            logger.warning(f"断开 ES 连接时出现警告: {str(e)}")

    def connect_milvus(self) -> None:
        """连接到 Milvus 并加载集合"""
        self._milvus.connect()
        self._milvus.load_collection()

    def disconnect_milvus(self) -> None:
        """断开 Milvus 连接"""
        self._milvus.disconnect()

    def connect_all(self) -> None:
        """连接到所有服务"""
        self.connect_es()
        self.connect_milvus()

    def disconnect_all(self) -> None:
        """断开所有连接"""
        self.disconnect_es()
        self.disconnect_milvus()

    def _embed_text(self, text: str):
        """将文本向量化"""
        if self._embedding is None:
            raise RuntimeError("向量化服务未初始化，无法进行文本查询")
        return self._embedding.embed(text, add_prompt=True)

    def _search_es(
        self,
        query_text: str,
        top_k: int = 10,
        fields: Optional[List[str]] = None,
    ) -> List[Dict]:
        """使用 ES 进行关键词检索"""
        if not self._es_connected or self.es is None:
            raise RuntimeError("未连接到 Elasticsearch，请先调用 connect_es()")

        if fields is None:
            fields = ["title^2", "abstract"]

        search_body = {
            "query": {
                "bool": {
                    "must": [
                        {"multi_match": {"query": query_text, "fields": fields, "type": "best_fields"}}
                    ],
                    "should": [
                        {"match_phrase": {"title": {"query": query_text, "boost": 3.0}}}
                    ],
                }
            },
            "_source": ["paper_id", "title", "abstract", "year", "pub_name", "authors", "doi", "citation", "keywords", "keyword", "key_words"],
            "size": top_k,
            "sort": [{"_score": "desc"}],
        }

        try:
            response = self.es.search(index=self.es_index_name, body=search_body)
            hits = response.get("hits", {}).get("hits", [])

            search_results = []
            for hit in hits:
                source = hit.get("_source", {})
                paper_id = source.get("paper_id") or source.get("id") or ""
                try:
                    citation = int(source.get("citation") or 0)
                except (ValueError, TypeError):
                    citation = 0

                keywords_raw = source.get("keywords") or source.get("keyword") or source.get("key_words") or []
                result = {
                    "id": str(paper_id).strip() if paper_id else "",
                    "paper_id": paper_id,
                    "score": hit.get("_score", 0.0),
                    "title": source.get("title", ""),
                    "abstract": clean_abstract(source.get("abstract", "")),
                    "year": source.get("year"),
                    "pub_name": source.get("pub_name", ""),
                    "authors": source.get("authors", []),
                    "doi": source.get("doi", ""),
                    "citation": citation,
                    "keywords": clean_keywords(keywords_raw),
                }
                search_results.append(result)
            return search_results

        except AuthorizationException as e:
            raise AuthorizationException(f"权限错误：无法访问索引 '{self.es_index_name}': {str(e)}") from e
        except NotFoundError as e:
            raise NotFoundError(f"索引不存在：未找到索引 '{self.es_index_name}'") from e
        except Exception as e:
            logger.error(f"ES 检索过程中发生错误: {str(e)}")
            raise

    def _fetch_es_docs_by_ids(self, doc_ids: List[str]) -> Dict[str, Dict]:
        """批量从 ES 获取文档信息"""
        if not doc_ids:
            return {}
        if not self._es_connected or self.es is None:
            raise RuntimeError("未连接到 Elasticsearch")

        unique_ids = sorted({str(doc_id).strip() for doc_id in doc_ids if str(doc_id).strip()})
        if not unique_ids:
            return {}

        search_body = {
            "query": {"terms": {"_id": unique_ids}},
            "_source": ["paper_id", "title", "abstract", "year", "pub_name", "authors", "doi", "citation", "keywords", "keyword", "key_words"],
            "size": len(unique_ids),
        }

        try:
            response = self.es.search(index=self.es_index_name, body=search_body)
            hits = response.get("hits", {}).get("hits", [])

            doc_map = {}
            for hit in hits:
                source = hit.get("_source", {})
                paper_id = str(source.get("paper_id") or hit.get("_id", "")).strip()
                if not paper_id:
                    continue
                try:
                    citation = int(source.get("citation") or 0)
                except (ValueError, TypeError):
                    citation = 0
                keywords_raw = source.get("keywords") or source.get("keyword") or source.get("key_words") or []
                doc_map[paper_id] = {
                    "paper_id": paper_id,
                    "title": source.get("title", ""),
                    "abstract": clean_abstract(source.get("abstract", "")),
                    "year": source.get("year"),
                    "pub_name": source.get("pub_name", ""),
                    "authors": source.get("authors", []),
                    "doi": source.get("doi", ""),
                    "citation": citation,
                    "keywords": clean_keywords(keywords_raw),
                }

            found_ids = set(doc_map.keys())
            missing_ids = set(unique_ids) - found_ids
            if missing_ids:
                retry_body = {
                    "query": {"terms": {"paper_id": list(missing_ids)}},
                    "_source": ["paper_id", "title", "abstract", "year", "pub_name", "authors", "doi", "citation", "keywords", "keyword", "key_words"],
                    "size": len(missing_ids),
                }
                try:
                    retry_resp = self.es.search(index=self.es_index_name, body=retry_body)
                    for hit in retry_resp.get("hits", {}).get("hits", []):
                        source = hit.get("_source", {})
                        paper_id = str(source.get("paper_id") or hit.get("_id", "")).strip()
                        if not paper_id or paper_id in doc_map:
                            continue
                        kw = source.get("keywords") or source.get("keyword") or source.get("key_words") or []
                        if isinstance(kw, str):
                            kw = [x.strip() for x in kw.replace(";", ",").split(",") if x.strip()]
                        elif not isinstance(kw, list):
                            kw = []
                        try:
                            citation = int(source.get("citation") or 0)
                        except (ValueError, TypeError):
                            citation = 0
                        doc_map[paper_id] = {
                            "paper_id": paper_id,
                            "title": source.get("title", ""),
                            "abstract": clean_abstract(source.get("abstract", "")),
                            "year": source.get("year"),
                            "pub_name": source.get("pub_name", ""),
                            "authors": source.get("authors", []),
                            "doi": source.get("doi", ""),
                            "citation": citation,
                            "keywords": kw,
                        }
                except Exception as retry_e:
                    logger.warning(f"paper_id 重试查询失败: {str(retry_e)}")

            return doc_map
        except Exception as e:
            logger.error(f"根据 ID 从 ES 获取文档详情失败: {str(e)}")
            raise

    def _search_milvus(
        self,
        query_vector,
        top_k: int = 10,
        search_params: Optional[Dict] = None,
    ) -> List[Dict]:
        """使用 Milvus 进行向量检索"""
        return self._milvus.search(query_vector, top_k=top_k, search_params=search_params)

    def _rerank_results(
        self,
        query_text: str,
        results: List[Dict],
        top_n: Optional[int] = None,
    ) -> List[Dict]:
        """使用 Reranker 对结果二次排序"""
        if self._reranker is None:
            return results
        return self._reranker.rerank(query_text, results, top_n=top_n)

    def hybrid_search(
        self,
        query_text: str,
        top_k: int = 20,
        retriever_top_k: Optional[int] = None,
        es_fields: Optional[List[str]] = None,
        milvus_search_params: Optional[Dict] = None,
        lexical_weight: Optional[float] = None,
        vector_weight: Optional[float] = None,
        normalize_method: str = "min_max",
        use_reranker: bool = True,
    ) -> List[Dict]:
        """混合检索：ES + Milvus 并集去重，Reranker 取 top10"""
        es_topk, milvus_topk = calculate_dynamic_retrieval_topk(query_text)

        es_results = self._search_es(query_text, top_k=es_topk, fields=es_fields)
        query_vector = self._embed_text(query_text)
        milvus_results = self._search_milvus(query_vector, top_k=milvus_topk, search_params=milvus_search_params)

        logger.info(f"ES 检索返回 {len(es_results)}/{es_topk} 条，Milvus 返回 {len(milvus_results)}/{milvus_topk} 条")

        result_dict = {}
        for result in es_results:
            doc_id = result["id"]
            if doc_id not in result_dict:
                result_dict[doc_id] = {
                    "id": doc_id,
                    "paper_id": result.get("paper_id", doc_id),
                    "title": result.get("title", ""),
                    "abstract": result.get("abstract", ""),
                    "year": result.get("year"),
                    "pub_name": result.get("pub_name", ""),
                    "authors": result.get("authors", []),
                    "doi": result.get("doi", ""),
                    "citation": result.get("citation", 0),
                    "keywords": result.get("keywords", []),
                    "es_score": result["score"],
                    "es_raw_score": result["score"],
                    "vector_score": 0.0,
                    "vector_distance": None,
                }
            else:
                if result["score"] > result_dict[doc_id]["es_score"]:
                    result_dict[doc_id]["es_score"] = result["score"]
                    result_dict[doc_id]["es_raw_score"] = result["score"]
                for k in ["year", "pub_name", "authors", "doi", "citation", "keywords"]:
                    if result.get(k) is not None:
                        result_dict[doc_id][k] = result.get(k)

        for result in milvus_results:
            doc_id = str(result["id"])
            if doc_id not in result_dict:
                result_dict[doc_id] = {
                    "id": doc_id,
                    "paper_id": doc_id,
                    "title": "",
                    "abstract": "",
                    "year": None,
                    "pub_name": "",
                    "authors": [],
                    "doi": "",
                    "citation": 0,
                    "keywords": [],
                    "es_score": 0.0,
                    "es_raw_score": None,
                    "vector_score": 0.0,
                    "vector_distance": result["distance"],
                }
            elif result_dict[doc_id]["vector_distance"] is None or result["distance"] < result_dict[doc_id]["vector_distance"]:
                result_dict[doc_id]["vector_distance"] = result["distance"]

        missing_ids = [did for did, r in result_dict.items() if not r.get("title") and not r.get("abstract")]
        if missing_ids:
            try:
                es_doc_map = self._fetch_es_docs_by_ids(missing_ids)
                for doc_id in missing_ids:
                    info = es_doc_map.get(doc_id)
                    if info:
                        for k in ["title", "abstract", "paper_id", "year", "pub_name", "authors", "doi", "citation", "keywords"]:
                            result_dict[doc_id][k] = info.get(k, result_dict[doc_id].get(k))
            except Exception:
                logger.warning("补齐 ES 信息时发生异常", exc_info=True)

        all_results = list(result_dict.values())

        if use_reranker:
            rerank_missing = [r["id"] for r in all_results if not (r.get("title") or "").strip() and not (r.get("abstract") or "").strip()]
            if rerank_missing:
                try:
                    rerank_map = self._fetch_es_docs_by_ids(rerank_missing)
                    for r in all_results:
                        if r["id"] in rerank_missing and r["id"] in rerank_map:
                            info = rerank_map[r["id"]]
                            for k in ["title", "abstract", "paper_id", "year", "pub_name", "authors", "doi", "citation", "keywords"]:
                                r[k] = info.get(k, r.get(k))
                except Exception as e:
                    logger.error(f"Reranker 前补齐失败: {str(e)}", exc_info=True)

            reranker_top_n = 10
            sorted_results = self._rerank_results(query_text, all_results, top_n=reranker_top_n)
            sorted_results = sorted_results[:top_k] if top_k < reranker_top_n else sorted_results
        else:
            sorted_results = sorted(all_results, key=lambda x: x.get("es_score", 0.0), reverse=True)[:top_k]

        return sorted_results

    async def _search_es_async(self, query_text: str, top_k: int = 10, fields=None):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            _thread_pool,
            lambda: self._search_es(query_text, top_k, fields),
        )

    async def _embed_text_async(self, text: str):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(_thread_pool, lambda: self._embed_text(text))

    async def _search_milvus_async(self, query_vector, top_k: int = 10, search_params=None):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            _thread_pool,
            lambda: self._search_milvus(query_vector, top_k, search_params),
        )

    async def _fetch_es_docs_by_ids_async(self, doc_ids: List[str]):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(_thread_pool, lambda: self._fetch_es_docs_by_ids(doc_ids))

    async def _rerank_results_async(self, query_text: str, results: List[Dict], top_n=None):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            _thread_pool,
            lambda: self._rerank_results(query_text, results, top_n),
        )

    async def hybrid_search_async(
        self,
        query_text: str,
        top_k: int = 20,
        retriever_top_k: Optional[int] = None,
        es_fields: Optional[List[str]] = None,
        milvus_search_params: Optional[Dict] = None,
        lexical_weight: Optional[float] = None,
        vector_weight: Optional[float] = None,
        normalize_method: str = "min_max",
        use_reranker: bool = True,
    ) -> List[Dict]:
        """异步混合检索（ES 与向量化并行）"""
        es_topk, milvus_topk = calculate_dynamic_retrieval_topk(query_text)

        es_task = self._search_es_async(query_text, top_k=es_topk, fields=es_fields)
        embed_task = self._embed_text_async(query_text)
        es_results, query_vector = await asyncio.gather(es_task, embed_task)

        milvus_results = await self._search_milvus_async(
            query_vector, top_k=milvus_topk, search_params=milvus_search_params
        )

        result_dict = {}
        for result in es_results:
            doc_id = result["id"]
            if doc_id not in result_dict:
                result_dict[doc_id] = {
                    "id": doc_id,
                    "paper_id": result.get("paper_id", doc_id),
                    "title": result.get("title", ""),
                    "abstract": result.get("abstract", ""),
                    "year": result.get("year"),
                    "pub_name": result.get("pub_name", ""),
                    "authors": result.get("authors", []),
                    "doi": result.get("doi", ""),
                    "citation": result.get("citation", 0),
                    "keywords": result.get("keywords", []),
                    "es_score": result["score"],
                    "es_raw_score": result["score"],
                    "vector_score": 0.0,
                    "vector_distance": None,
                }
            else:
                if result["score"] > result_dict[doc_id]["es_score"]:
                    result_dict[doc_id]["es_score"] = result["score"]
                    result_dict[doc_id]["es_raw_score"] = result["score"]
                for k in ["year", "pub_name", "authors", "doi", "citation", "keywords"]:
                    if result.get(k) is not None:
                        result_dict[doc_id][k] = result.get(k)

        for result in milvus_results:
            doc_id = str(result["id"])
            if doc_id not in result_dict:
                result_dict[doc_id] = {
                    "id": doc_id,
                    "paper_id": doc_id,
                    "title": "",
                    "abstract": "",
                    "year": None,
                    "pub_name": "",
                    "authors": [],
                    "doi": "",
                    "citation": 0,
                    "keywords": [],
                    "es_score": 0.0,
                    "es_raw_score": None,
                    "vector_score": 0.0,
                    "vector_distance": result["distance"],
                }
            elif result_dict[doc_id]["vector_distance"] is None or result["distance"] < result_dict[doc_id]["vector_distance"]:
                result_dict[doc_id]["vector_distance"] = result["distance"]

        missing_ids = [did for did, r in result_dict.items() if not r.get("title") and not r.get("abstract")]
        if missing_ids:
            try:
                es_doc_map = await self._fetch_es_docs_by_ids_async(missing_ids)
                for doc_id in missing_ids:
                    info = es_doc_map.get(doc_id)
                    if info:
                        for k in ["title", "abstract", "paper_id", "year", "pub_name", "authors", "doi", "citation", "keywords"]:
                            result_dict[doc_id][k] = info.get(k, result_dict[doc_id].get(k))
            except Exception:
                pass

        all_results = list(result_dict.values())

        if use_reranker:
            rerank_missing = [r["id"] for r in all_results if not (r.get("title") or "").strip() and not (r.get("abstract") or "").strip()]
            if rerank_missing:
                try:
                    rerank_map = await self._fetch_es_docs_by_ids_async(rerank_missing)
                    for r in all_results:
                        if r["id"] in rerank_missing and r["id"] in rerank_map:
                            info = rerank_map[r["id"]]
                            for k in ["title", "abstract", "paper_id", "year", "pub_name", "authors", "doi", "citation", "keywords"]:
                                r[k] = info.get(k, r.get(k))
                except Exception:
                    pass

            reranker_top_n = 10
            sorted_results = await self._rerank_results_async(query_text, all_results, top_n=reranker_top_n)
            sorted_results = sorted_results[:top_k] if top_k < reranker_top_n else sorted_results
        else:
            sorted_results = sorted(all_results, key=lambda x: x.get("es_score", 0.0), reverse=True)[:top_k]

        return sorted_results

    def find_similar_papers(
        self,
        paper_id: str,
        top_k: int = 10,
        exclude_self: bool = True,
    ) -> List[Dict]:
        """根据论文 ID 查找相似论文（基于向量相似度）"""
        doc_map = self._fetch_es_docs_by_ids([paper_id])
        if not doc_map or paper_id not in doc_map:
            return []

        target = doc_map[paper_id]
        title = target.get("title", "")
        abstract = target.get("abstract", "")
        if not title and not abstract:
            return []

        embed_text = f"{title} {abstract}".strip()
        query_vector = self._embed_text(embed_text)

        search_top_k = top_k + 1 if exclude_self else top_k
        milvus_results = self._search_milvus(query_vector, top_k=search_top_k)
        if not milvus_results:
            return []

        if exclude_self:
            milvus_results = [r for r in milvus_results if str(r["id"]) != str(paper_id)][:top_k]

        result_ids = [str(r["id"]) for r in milvus_results]
        result_docs = self._fetch_es_docs_by_ids(result_ids)

        similar_papers = []
        for result in milvus_results:
            doc_id = str(result["id"])
            distance = result.get("distance", 0)
            doc_info = result_docs.get(doc_id)
            if not doc_info:
                continue
            similarity_score = max(0, min(100, int((1 - distance / 2) * 100)))
            similar_papers.append({
                "id": doc_id,
                "title": doc_info.get("title", ""),
                "abstract": doc_info.get("abstract", ""),
                "authors": doc_info.get("authors", []),
                "year": doc_info.get("year"),
                "journal": doc_info.get("pub_name", ""),
                "doi": doc_info.get("doi", ""),
                "citationCount": doc_info.get("citation", 0),
                "keywords": doc_info.get("keywords", []),
                "similarityScore": similarity_score,
                "distance": distance,
            })
        return similar_papers

    async def find_similar_papers_async(
        self,
        paper_id: str,
        top_k: int = 10,
        exclude_self: bool = True,
    ) -> List[Dict]:
        """异步查找相似论文"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            _thread_pool,
            lambda: self.find_similar_papers(paper_id, top_k, exclude_self),
        )

    def get_stats(self) -> Dict:
        """获取所有服务统计信息"""
        stats = {}
        if self._es_connected and self.es is not None:
            try:
                es_stats = self.es.indices.stats(index=self.es_index_name)
                idx = es_stats.get("indices", {}).get(self.es_index_name, {})
                stats["es"] = {
                    "index_name": self.es_index_name,
                    "total_docs": idx.get("total", {}).get("docs", {}).get("count", 0),
                    "total_size": idx.get("total", {}).get("store", {}).get("size_in_bytes", 0),
                }
            except Exception as e:
                stats["es"] = {"error": str(e)}
        else:
            stats["es"] = {"status": "not_connected"}

        stats["milvus"] = self._milvus.get_stats()
        return stats
