#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
翻译工具函数
"""

import os
import logging
from typing import Optional, Any

logger = logging.getLogger(__name__)

# 导入向量化 API 客户端
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from config import get_api_key


def translate_chinese_to_english(
    chinese_text: str,
    client: Optional[Any] = None,
    gen_model: str = "qwen3:4b"
) -> str:
    """
    将中文文本翻译成英文
    
    Args:
        chinese_text: 中文文本
        client: OpenAI 客户端实例（如果为 None，会创建新实例）
        gen_model: 生成模型名称
        
    Returns:
        英文翻译文本，如果翻译失败则返回空字符串
    """
    if not chinese_text or not chinese_text.strip():
        return ""
    
    if not OPENAI_AVAILABLE:
        logger.warning("OpenAI 客户端不可用，无法翻译中文查询")
        return ""
    
    try:
        # 如果没有提供客户端，创建临时客户端
        if client is None:
            api_base_url = os.environ.get("API_BASE_URL", "https://api.acemap.cn/v1")
            api_key = get_api_key("API_KEY", "翻译API密钥")
            temp_client = OpenAI(
                base_url=api_base_url,
                api_key=api_key
            )
        else:
            temp_client = client
        
        system_prompt = (
            "You are a professional translation engine. "
            "Translate Chinese text into English. "
            "Output only the English translation. "
            "Do not add explanations, notes, or any extra text."
        )

        user_content = chinese_text.strip()

        prompt = f"请将以下中文文本翻译成英文，只返回英文翻译，不要包含任何其他内容：\n{chinese_text}"
        
        resp = temp_client.chat.completions.create(
            model=gen_model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_content,
                },
            ],
            temperature=0.0,
            top_p=1.0,            # 关闭 nucleus sampling 的随机性
        )
        
        if resp.choices and resp.choices[0].message:
            content = resp.choices[0].message.content or ""
            if content:
                # 做一次轻量级后处理，尽量去掉可能出现的引号、包裹符号等
                translated = content.strip()

                # 只取第一行非空文本，防止模型万一返回了多行解释
                lines = [ln.strip() for ln in translated.splitlines() if ln.strip()]
                if lines:
                    translated = lines[0]
                else:
                    translated = ""

                # 去掉可能包裹在外面的引号或反引号
                translated = translated.strip("`").strip('"').strip("'").strip()

                logger.info(f"中文查询翻译成功: '{chinese_text}' -> '{translated}'")
                return translated
        
        logger.warning(f"翻译返回空结果: {chinese_text}")
        return ""
        
    except Exception as e:
        logger.error(f"翻译中文查询失败: {str(e)}", exc_info=True)
        return ""

