#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Milvus 向量检索器
负责向量相似度检索，支持 L2、IP、COSINE 等距离度量
"""

import logging
from typing import List, Dict, Optional
import numpy as np
from pymilvus import connections, Collection, utility

from config.constants import DEFAULT_EMBED_DTYPE

logger = logging.getLogger(__name__)


class MilvusSearcher:
    """
    Milvus 向量检索器

    功能:
    - 连接 Milvus 服务器
    - 加载集合到内存
    - 执行向量相似度搜索
    """

    def __init__(
        self,
        host: str = "localhost",
        port: str = "19530",
        collection_name: str = "idea_searcher_youqi",
        dimension: int = 768,
        metric_type: str = "L2",
        timeout: int = 30,
        alias: str = "default",
    ):
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.dimension = dimension
        self.metric_type = metric_type
        self.timeout = timeout
        self.alias = alias
        self.collection: Optional[Collection] = None
        self._connected = False

    def connect(self) -> None:
        """连接到 Milvus 服务器"""
        try:
            logger.info(f"正在连接到 Milvus 服务器: {self.host}:{self.port}...")
            connections.connect(
                alias=self.alias,
                host=self.host,
                port=self.port,
                timeout=self.timeout,
            )
            self._connected = True
            logger.info(f"✓ 成功连接到 Milvus 服务器: {self.host}:{self.port}")
        except Exception as e:
            self._connected = False
            logger.error(f"✗ 连接 Milvus 失败: {str(e)}")
            raise

    def disconnect(self) -> None:
        """断开与 Milvus 服务器的连接"""
        try:
            connections.disconnect(self.alias)
            self._connected = False
            self.collection = None
            logger.info("✓ 已断开与 Milvus 的连接")
        except Exception as e:
            logger.warning(f"断开 Milvus 连接时出现警告: {str(e)}")

    def load_collection(self) -> None:
        """加载 Milvus 集合到内存"""
        if not self._connected:
            raise RuntimeError("未连接到 Milvus，请先调用 connect()")

        if not utility.has_collection(self.collection_name):
            raise ValueError(f"集合 {self.collection_name} 不存在")

        self.collection = Collection(self.collection_name)
        self.collection.load()
        logger.info(f"✓ 成功加载集合: {self.collection_name}")
        logger.info(f"  集合中的向量数量: {self.collection.num_entities}")

    def search(
        self,
        query_vector: np.ndarray,
        top_k: int = 10,
        search_params: Optional[Dict] = None,
    ) -> List[Dict]:
        """
        执行向量检索

        Args:
            query_vector: 查询向量
            top_k: 返回 top-k 个结果
            search_params: 搜索参数（可选）

        Returns:
            检索结果列表，每个结果包含 'id' 和 'distance'
        """
        if self.collection is None:
            raise RuntimeError("集合未加载，请先调用 load_collection()")

        if len(query_vector) != self.dimension:
            if len(query_vector) > self.dimension:
                query_vector = query_vector[: self.dimension]
            else:
                raise ValueError(
                    f"查询向量维度 ({len(query_vector)}) 小于集合维度 ({self.dimension})"
                )

        query_vector = query_vector.astype(DEFAULT_EMBED_DTYPE).tolist()

        if search_params is None:
            search_params = {
                "metric_type": self.metric_type,
                "params": {"search_list": 100},
            }

        results = self.collection.search(
            data=[query_vector],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["id"],
        )

        search_results = []
        for hit in results[0]:
            search_results.append({"id": hit.id, "distance": hit.distance})

        return search_results

    def get_stats(self) -> Dict:
        """获取 Milvus 统计信息"""
        if self.collection is not None:
            return {
                "collection_name": self.collection_name,
                "num_entities": self.collection.num_entities,
                "dimension": self.dimension,
                "metric_type": self.metric_type,
            }
        return {"status": "not_loaded"}
