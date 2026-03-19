#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
回答生成工具函数
"""

import os
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

# 导入向量化 API 客户端
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from config import get_api_key


def generate_answer_from_papers(
    query: str,
    papers: List[Dict[str, Any]],
    client: Optional[Any] = None,
    gen_model: str = "qwen3:4b",
    min_score: int = 70
) -> str:
    """
    根据检索到的文献生成回答
    
    Args:
        query: 用户查询
        papers: 论文列表（包含title, abstract, relevanceScore等字段）
        client: OpenAI 客户端实例（如果为 None，会创建新实例）
        gen_model: 生成模型名称
        min_score: 最低分数阈值，只使用分数>=min_score的论文
        
    Returns:
        生成的回答文本，如果没有符合条件的论文则返回英文提示信息
    """
    if not query or not query.strip():
        return ""
    
    if not OPENAI_AVAILABLE:
        logger.warning("OpenAI 客户端不可用，无法生成回答")
        return "Sorry, the answer generation service is temporarily unavailable."
    
    # 筛选分数>=min_score的论文
    filtered_papers = [
        paper for paper in papers 
        if paper.get('relevanceScore', 0) >= min_score
    ]
    
    # 如果没有符合条件的论文，返回提示信息
    if not filtered_papers:
        logger.info(f"没有找到分数>={min_score}的论文，返回提示信息")
        return "Sorry, there are currently no articles in the database that match your search query. We are working hard to expand the database."
    
    try:
        # 如果没有提供客户端，创建临时客户端
        if client is None:
            api_base_url = os.environ.get("API_BASE_URL", "https://api.acemap.cn/v1")
            api_key = get_api_key("API_KEY", "生成回答API密钥")
            temp_client = OpenAI(
                base_url=api_base_url,
                api_key=api_key
            )
        else:
            temp_client = client
        
        # 构建prompt，包含所有符合条件的论文信息
        papers_text = ""
        for idx, paper in enumerate(filtered_papers, start=1):
            title = paper.get('title', 'N/A')
            abstract = paper.get('abstract', 'N/A')
            papers_text += f"[{idx}] title{idx}:{title},abstract{idx}:{abstract}\n"
        
        prompt = f"""Please answer the following question: {query}

Only use the information from the articles below. Do not use common sense, training memory, or external knowledge to supplement your answer. Any conclusion must be followed by a citation.

{papers_text}

Please provide a comprehensive answer based solely on the above articles, with citations for each statement."""

        resp = temp_client.chat.completions.create(
            model=gen_model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0.7,
        )
        
        if resp.choices and resp.choices[0].message:
            content = resp.choices[0].message.content
            if content:
                answer = content.strip()
                logger.info(f"成功生成回答，使用了 {len(filtered_papers)} 篇论文")
                return answer
        
        logger.warning(f"生成回答返回空结果")
        return "Sorry, failed to generate an answer. Please try again."
        
    except Exception as e:
        logger.error(f"生成回答失败: {str(e)}", exc_info=True)
        return "Sorry, an error occurred while generating the answer. Please try again later."

