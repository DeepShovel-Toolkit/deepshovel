#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
系统常量与安全密钥管理
包含 Reranker、Embedding 等模块的默认常量，以及 get_api_key 函数
"""

import os
import logging
from typing import Optional, List
import numpy as np

logger = logging.getLogger(__name__)

# ==================== Reranker 常量 ====================
DEFAULT_RERANKER_MAX_TOKENS = 512
DEFAULT_RERANKER_SAFETY_MARGIN = 30
DEFAULT_RERANKER_QUERY_RESERVED = 120
DEFAULT_RERANKER_DOC_FALLBACK = 170
DEFAULT_RERANKER_SCORE_THRESHOLD = -999

# ==================== Embedding 常量 ====================
# 使用 np.float16 以保证与 Milvus 兼容
DEFAULT_EMBED_DTYPE = np.float16


def get_api_key(
    env_var_name: str,
    description: str = "API密钥",
    fallback_env_vars: Optional[List[str]] = None
) -> str:
    """
    安全地从环境变量获取API密钥

    Args:
        env_var_name: 主要环境变量名称
        description: 密钥描述（用于错误提示）
        fallback_env_vars: 可选回退环境变量列表

    Returns:
        API密钥字符串

    Raises:
        ValueError: 所有环境变量都未设置时
    """
    api_key = os.environ.get(env_var_name)
    if (not api_key or not api_key.strip()) and fallback_env_vars:
        for fallback_var in fallback_env_vars:
            api_key = os.environ.get(fallback_var)
            if api_key and api_key.strip():
                logger.info(f"使用回退环境变量 {fallback_var} 获取 {description}")
                break

    if not api_key or not api_key.strip():
        env_vars_to_check = [env_var_name]
        if fallback_env_vars:
            env_vars_to_check.extend(fallback_env_vars)
        env_vars_str = " 或 ".join(env_vars_to_check)
        raise ValueError(
            f"{description}未设置！\n"
            f"请设置环境变量 {env_vars_str}，例如：\n"
            f"  export {env_var_name}=your-api-key-here\n"
            f"或者在 .env 文件中设置（不要提交到Git）"
        )
    return api_key.strip()
