#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
配置管理模块
包含系统常量和配置管理函数
"""

import os
import logging
from typing import Optional, List

logger = logging.getLogger(__name__)

# ==================== 常量定义 ====================

DEFAULT_EMBED_DTYPE = "float16"
DEFAULT_RERANKER_MAX_TOKENS = 512  # Model's maximum context length
DEFAULT_RERANKER_SAFETY_MARGIN = 30  # Safety margin to avoid exceeding limit (increased for English text)
DEFAULT_RERANKER_QUERY_RESERVED = 120  # Reserved tokens for query (increased)
DEFAULT_RERANKER_DOC_FALLBACK = 170  # Fallback document token limit (reduced to be more conservative)
DEFAULT_RERANKER_SCORE_THRESHOLD = -999


# ==================== 安全密钥管理 ====================

def get_api_key(
    env_var_name: str, 
    description: str = "API密钥",
    fallback_env_vars: Optional[List[str]] = None
) -> str:
    """
    安全地从环境变量获取API密钥
    
    如果环境变量不存在，会抛出明确的错误提示，避免使用硬编码的密钥
    
    Args:
        env_var_name: 主要环境变量名称（如 "API_KEY"）
        description: 密钥的描述（用于错误提示）
        fallback_env_vars: 可选的回退环境变量名称列表（按优先级顺序）
        
    Returns:
        API密钥字符串
        
    Raises:
        ValueError: 如果所有环境变量都未设置
    """
    # 首先尝试主要环境变量
    api_key = os.environ.get(env_var_name)
    
    # 如果主要环境变量不存在，尝试回退环境变量
    if (not api_key or not api_key.strip()) and fallback_env_vars:
        for fallback_var in fallback_env_vars:
            api_key = os.environ.get(fallback_var)
            if api_key and api_key.strip():
                logger.info(f"使用回退环境变量 {fallback_var} 获取 {description}")
                break
    
    # 如果所有环境变量都不存在，抛出错误
    if not api_key or not api_key.strip():
        env_vars_to_check = [env_var_name]
        if fallback_env_vars:
            env_vars_to_check.extend(fallback_env_vars)
        
        env_vars_str = " 或 ".join([f"{var}" for var in env_vars_to_check])
        raise ValueError(
            f"{description}未设置！\n"
            f"请设置环境变量 {env_vars_str}，例如：\n"
            f"  export {env_var_name}=your-api-key-here\n"
            f"或者在 .env 文件中设置（不要提交到Git）\n"
            f"  注意：为了安全，请勿在代码中硬编码API密钥"
        )
    return api_key.strip()

