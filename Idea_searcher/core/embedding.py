#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Embedding 服务
负责文本向量化，用于向量检索
"""

import logging
from typing import Optional
import numpy as np

from config.constants import DEFAULT_EMBED_DTYPE, get_api_key

logger = logging.getLogger(__name__)

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# 文献检索专用 prompt
_QUERY_PROMPT = "Find relevant research papers and academic literature about: "


class EmbeddingService:
    """
    文本向量化服务

    使用 OpenAI 兼容 API 进行文本嵌入
    """

    def __init__(
        self,
        api_base_url: str,
        api_key: Optional[str] = None,
        embed_model: str = "qwen3-embedding:4b",
        dimension: int = 768,
    ):
        self.embed_model = embed_model
        self.dimension = dimension
        self.client = None

        if api_base_url and OPENAI_AVAILABLE:
            try:
                if not api_key:
                    api_key = get_api_key("API_KEY", "向量化API密钥")
                self.client = OpenAI(base_url=api_base_url, api_key=api_key)
                logger.info(f"✓ Embedding 服务初始化成功: {api_base_url}")
            except Exception as e:
                logger.error(f"Embedding 服务初始化失败: {str(e)}")
                raise
        elif api_base_url and not OPENAI_AVAILABLE:
            logger.warning("OpenAI 客户端不可用，向量化功能将无法使用")

    def add_query_prompt(self, query: str) -> str:
        """为查询添加文献检索 prompt"""
        return f"{_QUERY_PROMPT}{query}"

    def embed(self, text: str, add_prompt: bool = True) -> np.ndarray:
        """
        将文本向量化

        Args:
            text: 输入文本
            add_prompt: 是否为文献检索添加 prompt

        Returns:
            向量数组
        """
        if self.client is None:
            raise RuntimeError("Embedding 客户端未初始化")

        if add_prompt:
            text = self.add_query_prompt(text)

        resp = self.client.embeddings.create(
            model=self.embed_model,
            input=[text],
        )
        vector = np.array(resp.data[0].embedding, dtype=DEFAULT_EMBED_DTYPE)

        if len(vector) > self.dimension:
            vector = vector[: self.dimension]
        elif len(vector) < self.dimension:
            padded = np.zeros(self.dimension, dtype=DEFAULT_EMBED_DTYPE)
            padded[: len(vector)] = vector
            vector = padded

        return vector
