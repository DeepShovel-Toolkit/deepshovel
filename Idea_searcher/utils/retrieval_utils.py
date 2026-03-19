#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
检索相关工具函数
"""

from typing import Tuple
from .text_utils import count_words


def calculate_dynamic_weights(query_text: str, short_threshold: int = 5, long_threshold: int = 12) -> Tuple[float, float]:
    """
    根据查询文本词数量动态计算权重
    
    Args:
        query_text: 查询文本
        short_threshold: 短查询的阈值（词数）
        long_threshold: 长查询的阈值（词数）
        
    Returns:
        (lexical_weight, vector_weight): ES 权重和向量检索权重
    """
    query_word_count = count_words(query_text)
    
    if query_word_count <= short_threshold:
        # 短查询：更依赖关键词检索
        lexical_weight = 0.65  # 0.6-0.7 之间
        vector_weight = 0.35   # 0.3-0.4 之间
    elif query_word_count <= long_threshold:
        # 中查询：更依赖关键词检索
        lexical_weight = 0.57  # 0.5-0.6 之间
        vector_weight = 0.43   # 0.4-0.5 之间
    else:
        # 长查询：更依赖语义检索
        lexical_weight = 0.5  # 0.4-0.5 之间
        vector_weight = 0.5   # 0.5-0.6 之间
    
    # 确保权重和为 1.0
    total = lexical_weight + vector_weight
    lexical_weight /= total
    vector_weight /= total
    
    return lexical_weight, vector_weight


def calculate_dynamic_retrieval_topk(
    query_text: str,
    short_threshold: int = 6,
    long_threshold: int = 12,
    short_es_topk: int = 30,
    short_milvus_topk: int = 10,
    medium_es_topk: int = 25,
    medium_milvus_topk: int = 15,
    long_es_topk: int = 20,
    long_milvus_topk: int = 20
) -> Tuple[int, int]:
    """
    根据查询文本词数量动态计算两个召回通路的召回量
    
    策略：
    - 短查询：更依赖ES关键词匹配，ES召回更多，Milvus召回较少
    - 中等查询：ES和Milvus均衡召回
    - 长查询：更依赖语义理解，Milvus召回更多，ES召回较少
    
    Args:
        query_text: 查询文本
        short_threshold: 短查询的阈值（词数），默认5
        long_threshold: 长查询的阈值（词数），默认12
        short_es_topk: 短查询时ES召回量，默认30
        short_milvus_topk: 短查询时Milvus召回量，默认10
        medium_es_topk: 中等查询时ES召回量，默认20
        medium_milvus_topk: 中等查询时Milvus召回量，默认20
        long_es_topk: 长查询时ES召回量，默认10
        long_milvus_topk: 长查询时Milvus召回量，默认30
        
    Returns:
        (es_topk, milvus_topk): ES召回量和Milvus召回量
    """
    import logging
    logger = logging.getLogger(__name__)
    
    query_word_count = count_words(query_text)
    
    if query_word_count <= short_threshold:
        # 短查询：ES召回更多，Milvus召回较少
        es_topk = short_es_topk
        milvus_topk = short_milvus_topk
        logger.debug(f"短查询（{query_word_count}词）：ES召回{es_topk}条，Milvus召回{milvus_topk}条")
    elif query_word_count <= long_threshold:
        # 中等查询：ES和Milvus均衡召回
        es_topk = medium_es_topk
        milvus_topk = medium_milvus_topk
        logger.debug(f"中等查询（{query_word_count}词）：ES召回{es_topk}条，Milvus召回{milvus_topk}条")
    else:
        # 长查询：Milvus召回更多，ES召回较少
        es_topk = long_es_topk
        milvus_topk = long_milvus_topk
        logger.debug(f"长查询（{query_word_count}词）：ES召回{es_topk}条，Milvus召回{milvus_topk}条")
    
    return es_topk, milvus_topk

