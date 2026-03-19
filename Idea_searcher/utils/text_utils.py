#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
文本处理工具函数
"""

import re
from typing import List, Union
from config import DEFAULT_RERANKER_MAX_TOKENS, DEFAULT_RERANKER_QUERY_RESERVED, DEFAULT_RERANKER_SAFETY_MARGIN, DEFAULT_RERANKER_DOC_FALLBACK


def clean_abstract(abstract: str) -> str:
    """
    清理摘要中的 JATS XML 标签和其他格式问题
    
    Args:
        abstract: 原始摘要文本
        
    Returns:
        清理后的摘要文本
    """
    if not abstract:
        return ""
    
    # 移除开头的 <jats:p> 标签（可能有空格）
    abstract = re.sub(r'^\s*<jats:p>\s*', '', abstract, flags=re.IGNORECASE)
    
    # 移除结尾的 </jats:p> 标签（可能有空格）
    abstract = re.sub(r'\s*</jats:p>\s*$', '', abstract, flags=re.IGNORECASE)
    
    # 移除所有 JATS 标签（包括嵌套的）
    abstract = re.sub(r'<jats:[^>]+>', '', abstract, flags=re.IGNORECASE)
    abstract = re.sub(r'</jats:[^>]+>', '', abstract, flags=re.IGNORECASE)
    
    # 移除引用标记（如 [1], [2], [1-3], [1,2,3] 等）
    # 匹配方括号内的数字、逗号、连字符的组合
    abstract = re.sub(r'\[\d+(?:[,\-]\d+)*\]', '', abstract)
    
    # 清理多余的空格
    abstract = re.sub(r'\s+', ' ', abstract)
    
    return abstract.strip()


def clean_keyword(keyword: str) -> str:
    """
    清理关键词：去除单引号、双引号和其他不需要的字符
    
    Args:
        keyword: 原始关键词
        
    Returns:
        清理后的关键词
    """
    if not keyword:
        return ""
    
    # 去除首尾空格
    keyword = keyword.strip()
    
    # 去除单引号和双引号（包括中文引号）
    keyword = keyword.strip("'\"''""")
    
    # 去除首尾空格（再次清理，因为引号可能带空格）
    keyword = keyword.strip()
    
    # 如果清理后为空，返回空字符串
    if not keyword:
        return ""
    
    return keyword


def clean_keywords(keywords: Union[str, List[str]]) -> List[str]:
    """
    清理关键词列表：处理字符串或列表格式的关键词
    
    Args:
        keywords: 关键词（可能是字符串或列表）
        
    Returns:
        清理后的关键词列表
    """
    if not keywords:
        return []
    
    # 如果是字符串，先分割
    if isinstance(keywords, str):
        # 按逗号或分号分割
        keyword_list = [kw.strip() for kw in keywords.replace(';', ',').split(',') if kw.strip()]
    elif isinstance(keywords, list):
        keyword_list = keywords
    else:
        return []
    
    # 清理每个关键词
    cleaned_keywords = []
    for kw in keyword_list:
        cleaned = clean_keyword(kw)
        if cleaned:  # 只添加非空关键词
            cleaned_keywords.append(cleaned)
    
    return cleaned_keywords


def contains_chinese(text: str) -> bool:
    """
    检测文本中是否包含中文字符
    
    Args:
        text: 输入文本
        
    Returns:
        如果包含中文字符返回 True，否则返回 False
    """
    if not text:
        return False
    
    # 使用正则表达式检测中文字符（包括中文标点）
    chinese_pattern = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]')
    return bool(chinese_pattern.search(text))


def count_words(text: str) -> int:
    """
    计算文本中的词数量（支持中英文混合）
    
    Args:
        text: 输入文本
        
    Returns:
        词的数量
    """
    text = text.strip()
    if not text:
        return 0
    
    # 按空格分词（处理英文）
    words = text.split()
    word_count = 0
    
    for word in words:
        # 检查是否包含中文字符
        chinese_chars = re.findall(r'[\u4e00-\u9fff]+', word)
        if chinese_chars:
            # 包含中文：按中文字符数估算词数（中文通常一个词是2个字符）
            chinese_text = ''.join(chinese_chars)
            chinese_word_count = max(1, len(chinese_text) // 2)  # 至少算1个词
            word_count += chinese_word_count
            
            # 移除中文字符，检查剩余部分（可能是英文或数字）
            remaining = re.sub(r'[\u4e00-\u9fff]+', '', word)
            if remaining.strip():
                word_count += 1  # 剩余部分算作1个词
        else:
            # 纯英文或数字，算作1个词
            word_count += 1
    
    return word_count


def estimate_token_length(text: str) -> int:
    """
    估算 token 数量（对英文文本使用非常保守的估算）
    
    对于英文文本，token 数量通常比字符数/4 更多，因为：
    - 标点符号可能单独算作 token
    - 单词可能被拆分（如 "don't" -> "don" + "'t"）
    - 空格也会占用 token
    - 特殊字符和编码可能增加 token 数
    
    使用非常保守的估算：每 2.5 个字符约 1 个 token，或按单词数估算（每个单词约 1.5 tokens）
    这样可以确保不会超过模型限制
    """
    if not text:
        return 0
    
    text = text.strip()
    if not text:
        return 0
    
    # 方法1：按字符数估算（非常保守：每2.5个字符1个token）
    # 使用浮点数除法然后向上取整，确保保守估算
    char_based = int(len(text) / 4) + 1  # +1 确保向上取整
    
    # 方法2：按单词数估算（每个单词约1.5个tokens，包括空格和标点）
    words = text.split()
    word_based = int(len(words) * 1.5) + 1 if words else 0  # +1 确保向上取整
    
    # 取两者中的较大值，确保非常保守的估算
    estimated = max(char_based, word_based, 1)
    
    return estimated


def truncate_text_for_reranker(
    query_text: str,
    document_text: str,
    max_tokens: int = DEFAULT_RERANKER_MAX_TOKENS,
    reserved_query_tokens: int = DEFAULT_RERANKER_QUERY_RESERVED,
    safety_margin: int = DEFAULT_RERANKER_SAFETY_MARGIN,
) -> str:
    """
    截断文档文本，确保 query + document 总 tokens <= max_tokens
    
    使用保守的 token 估算和安全边距，避免超过模型限制
    
    Args:
        query_text: 查询文本
        document_text: 要截断的文档文本
        max_tokens: 最大总 tokens（query + document），默认 512
        reserved_query_tokens: 为查询保留的 tokens，默认 100
        safety_margin: 安全边距，避免估算误差导致超限，默认 20
        
    Returns:
        截断后的文档文本
    """
    document_text = document_text.strip()
    if not document_text or max_tokens <= 0:
        return document_text

    # 估算查询的 token 数量
    query_token_len = estimate_token_length(query_text)
    
    # 计算文档可用的 tokens：max_tokens - query_tokens - reserved - safety_margin
    available = max_tokens - query_token_len - reserved_query_tokens - safety_margin
    
    # 确保 available 至少是一个合理的最小值
    if available <= 0:
        available = DEFAULT_RERANKER_DOC_FALLBACK
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(
            f"Query token length ({query_token_len}) is too large, using fallback document limit ({available})"
        )

    # 按单词切分并截断
    words = document_text.split()
    accumulated = 0
    truncated_words = []
    
    for word in words:
        # 估算每个单词的 token 数量（包括单词本身和后面的空格）
        # 对于英文，每个单词通常需要 1-2 个 tokens，加上空格
        word_token_len = estimate_token_length(word + " ")  # 包括空格
        
        if accumulated + word_token_len > available:
            break
        truncated_words.append(word)
        accumulated += word_token_len

    # 如果没有截断，返回原文
    if len(truncated_words) == len(words):
        # 即使没有截断，也要验证总长度不超过限制
        total_estimated = query_token_len + estimate_token_length(document_text)
        if total_estimated <= max_tokens - safety_margin:
            return document_text
        else:
            # 如果估算超过限制，需要进一步截断
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(
                f"Estimated total tokens ({total_estimated}) exceeds limit ({max_tokens}), "
                f"truncating document even though word-based truncation didn't trigger"
            )

    truncated_text = " ".join(truncated_words)
    
    # 最终验证：确保总 tokens 不超过限制
    final_total = query_token_len + estimate_token_length(truncated_text)
    if final_total > max_tokens - safety_margin:
        # 如果仍然超过，进一步截断
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(
            f"Final estimated tokens ({final_total}) still close to limit ({max_tokens}), "
            f"applying additional truncation"
        )
        # 进一步减少可用空间
        available = max_tokens - query_token_len - reserved_query_tokens - safety_margin * 2
        if available <= 0:
            available = DEFAULT_RERANKER_DOC_FALLBACK
        
        truncated_words = []
        accumulated = 0
        for word in words:
            word_token_len = estimate_token_length(word + " ")
            if accumulated + word_token_len > available:
                break
            truncated_words.append(word)
            accumulated += word_token_len
        truncated_text = " ".join(truncated_words)

    return truncated_text

