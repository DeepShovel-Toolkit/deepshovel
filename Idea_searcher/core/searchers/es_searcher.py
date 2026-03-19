#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Elasticsearch 检索器
负责关键词检索和BM25相关性排序
"""

import asyncio
import logging
from typing import List, Dict, Optional, Any
from concurrent.futures import ThreadPoolExecutor
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import AuthorizationException, NotFoundError

from .base import BaseSearcher, ConnectionException, QueryException
from utils.text_utils import clean_abstract, clean_keywords
from config.settings import ESSettings

logger = logging.getLogger(__name__)

# 全局线程池
_thread_pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="es_search_")


class ESSearcher(BaseSearcher):
    """
    Elasticsearch 检索器
    
    功能:
    - 全文关键词检索
    - BM25相关性排序
    - 短语精确匹配
    - 批量文档获取
    """
    
    def __init__(
        self,
        host: str = None,
        port: int = None,
        index_name: str = None,
        timeout: int = None,
        settings: ESSettings = None
    ):
        """
        初始化ES检索器
        
        Args:
            host: ES服务器地址
            port: ES端口
            index_name: 索引名称
            timeout: 请求超时时间
            settings: ES配置对象 (优先使用)
        """
        super().__init__()
        
        # 优先使用settings对象
        if settings:
            self.host = settings.host
            self.port = settings.port
            self.index_name = settings.index_name
            self.timeout = settings.timeout
        else:
            self.host = host or "localhost"
            self.port = port or 9200
            self.index_name = index_name or "idea_searcher.youqi_rag.20250411"
            self.timeout = timeout or 30
        
        self.es: Optional[Elasticsearch] = None
        self._connected = False
        
        logger.info(
            f"ES检索器配置: {self.host}:{self.port}, "
            f"索引: {self.index_name}"
        )
    
    def connect(self) -> None:
        """连接到Elasticsearch服务器"""
        try:
            es_url = f"http://{self.host}:{self.port}"
            logger.info(f"正在连接到 Elasticsearch: {es_url}")
            
            self.es = Elasticsearch(es_url, request_timeout=self.timeout)
            
            # 测试连接
            if not self.es.ping():
                raise ConnectionException("无法连接到 Elasticsearch 服务器")
            
            # 检查索引是否存在
            if not self.es.indices.exists(index=self.index_name):
                raise ConnectionException(f"索引 '{self.index_name}' 不存在")
            
            self._connected = True
            logger.info(f"✓ 成功连接到 Elasticsearch: {es_url}")
            
        except Exception as e:
            self._connected = False
            logger.error(f"✗ 连接 Elasticsearch 失败: {str(e)}")
            raise ConnectionException(f"ES连接失败: {str(e)}") from e
    
    def disconnect(self) -> None:
        """断开连接"""
        try:
            if self.es:
                self.es.close()
            self.es = None
            self._connected = False
            logger.info("✓ 已断开与 Elasticsearch 的连接")
        except Exception as e:
            logger.warning(f"断开 ES 连接时出现警告: {str(e)}")
    
    def search(
        self,
        query: str,
        top_k: int = 10,
        fields: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        执行ES关键词检索
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
            fields: 检索字段列表，默认 ["title^2", "abstract"]
            
        Returns:
            检索结果列表
            
        Raises:
            QueryException: 查询失败时抛出
        """
        if not self._connected or self.es is None:
            raise ConnectionException("未连接到 Elasticsearch，请先调用 connect()")
        
        if not self.validate_query(query):
            raise QueryException("无效的查询文本")
        
        if fields is None:
            fields = ["title^2", "abstract"]  # title权重更高
        
        # 构建ES查询
        search_body = {
            "query": {
                "bool": {
                    "must": [
                        {
                            "multi_match": {
                                "query": query,
                                "fields": fields,
                                "type": "best_fields"
                            }
                        }
                    ],
                    "should": [
                        {
                            # 短语精确匹配，额外加权
                            "match_phrase": {
                                "title": {
                                    "query": query,
                                    "boost": 3.0
                                }
                            }
                        }
                    ]
                }
            },
            "_source": [
                "paper_id", "title", "abstract", "year", "pub_name",
                "authors", "doi", "citation", "keywords", "keyword", "key_words"
            ],
            "size": top_k,
            "sort": [{"_score": "desc"}]
        }
        
        try:
            response = self.es.search(index=self.index_name, body=search_body)
            hits = response.get("hits", {}).get("hits", [])
            
            # 解析结果
            results = []
            for hit in hits:
                source = hit.get("_source", {})
                paper_id = source.get("paper_id") or source.get("id") or ""
                
                # 获取并清理数据
                citation = self._parse_citation(source.get("citation", 0))
                abstract = clean_abstract(source.get("abstract", ""))
                keywords = self._parse_keywords(source)
                
                result = {
                    "id": str(paper_id).strip() if paper_id else "",
                    "paper_id": paper_id,
                    "score": hit.get("_score", 0.0),
                    "title": source.get("title", ""),
                    "abstract": abstract,
                    "year": source.get("year"),
                    "pub_name": source.get("pub_name", ""),
                    "authors": source.get("authors", []),
                    "doi": source.get("doi", ""),
                    "citation": citation,
                    "keywords": keywords
                }
                results.append(result)
            
            logger.debug(f"ES检索返回 {len(results)}/{top_k} 条结果")
            return results
            
        except AuthorizationException as e:
            msg = f"权限错误：无法访问索引 '{self.index_name}': {str(e)}"
            logger.error(msg)
            raise QueryException(msg) from e
        except NotFoundError as e:
            msg = f"索引不存在：'{self.index_name}': {str(e)}"
            logger.error(msg)
            raise QueryException(msg) from e
        except Exception as e:
            logger.error(f"ES 检索失败: {str(e)}")
            raise QueryException(f"ES检索失败: {str(e)}") from e
    
    async def search_async(
        self,
        query: str,
        top_k: int = 10,
        fields: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """异步ES检索"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            _thread_pool,
            lambda: self.search(query, top_k, fields)
        )
    
    def fetch_docs_by_ids(self, doc_ids: List[str]) -> Dict[str, Dict]:
        """
        批量获取文档
        
        Args:
            doc_ids: 文档ID列表
            
        Returns:
            文档ID到文档内容的映射
        """
        if not doc_ids:
            return {}
        if not self._connected or self.es is None:
            raise ConnectionException("未连接到 Elasticsearch")
        
        unique_ids = sorted({str(doc_id).strip() for doc_id in doc_ids if str(doc_id).strip()})
        if not unique_ids:
            return {}
        
        logger.debug(f"批量获取 {len(unique_ids)} 个文档")
        
        # 使用terms查询批量获取
        search_body = {
            "query": {
                "terms": {
                    "_id": unique_ids
                }
            },
            "_source": [
                "paper_id", "title", "abstract", "year", "pub_name",
                "authors", "doi", "citation", "keywords", "keyword", "key_words"
            ],
            "size": len(unique_ids)
        }
        
        try:
            response = self.es.search(index=self.index_name, body=search_body)
            hits = response.get("hits", {}).get("hits", [])
            
            doc_map = {}
            for hit in hits:
                source = hit.get("_source", {})
                paper_id = str(source.get("paper_id") or hit.get("_id", "")).strip()
                if not paper_id:
                    continue
                
                doc_map[paper_id] = {
                    "paper_id": paper_id,
                    "title": source.get("title", ""),
                    "abstract": clean_abstract(source.get("abstract", "")),
                    "year": source.get("year"),
                    "pub_name": source.get("pub_name", ""),
                    "authors": source.get("authors", []),
                    "doi": source.get("doi", ""),
                    "citation": self._parse_citation(source.get("citation", 0)),
                    "keywords": self._parse_keywords(source)
                }
            
            found = len(doc_map)
            missing = len(unique_ids) - found
            if missing > 0:
                logger.warning(f"找到 {found}/{len(unique_ids)} 个文档，{missing} 个未找到")
            
            return doc_map
            
        except Exception as e:
            logger.error(f"批量获取文档失败: {str(e)}")
            raise QueryException(f"批量获取失败: {str(e)}") from e
    
    async def fetch_docs_by_ids_async(self, doc_ids: List[str]) -> Dict[str, Dict]:
        """异步批量获取文档"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            _thread_pool,
            lambda: self.fetch_docs_by_ids(doc_ids)
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """获取ES统计信息"""
        stats = super().get_stats()
        
        if self._connected and self.es is not None:
            try:
                es_stats = self.es.indices.stats(index=self.index_name)
                index_stats = es_stats.get("indices", {}).get(self.index_name, {})
                stats.update({
                    "index_name": self.index_name,
                    "total_docs": index_stats.get("total", {}).get("docs", {}).get("count", 0),
                    "total_size_bytes": index_stats.get("total", {}).get("store", {}).get("size_in_bytes", 0)
                })
            except Exception as e:
                logger.warning(f"获取 ES 统计信息失败: {str(e)}")
                stats["error"] = str(e)
        else:
            stats["status"] = "not_connected"
        
        return stats
    
    # ==================== 私有辅助方法 ====================
    
    @staticmethod
    def _parse_citation(citation: Any) -> int:
        """解析引用数"""
        try:
            return int(citation) if citation else 0
        except (ValueError, TypeError):
            return 0
    
    @staticmethod
    def _parse_keywords(source: Dict) -> List[str]:
        """解析关键词"""
        keywords_raw = (
            source.get("keywords") or 
            source.get("keyword") or 
            source.get("key_words") or 
            []
        )
        return clean_keywords(keywords_raw)

