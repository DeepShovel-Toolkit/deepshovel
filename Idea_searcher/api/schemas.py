#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
API 请求/响应模型
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class SearchRequest(BaseModel):
    """搜索请求"""
    query: str
    page: int = 1
    page_size: int = 10
    top_k: int = 50


class PaginationInfo(BaseModel):
    """分页信息"""
    page: int
    pageSize: int
    totalItems: int
    totalPages: int


class SearchResponse(BaseModel):
    """搜索响应"""
    papers: List[Dict[str, Any]]
    stats: Dict[str, Any]
    pagination: Optional[Dict[str, Any]] = None

    class Config:
        extra = "allow"


class SimilarRequest(BaseModel):
    """相似论文请求"""
    paper_id: str
    top_k: int = 10


class SimilarResponse(BaseModel):
    """相似论文响应"""
    papers: List[Dict[str, Any]]
    sourcePaper: Optional[Dict[str, Any]] = None

    class Config:
        extra = "allow"


class GenerateAnswerRequest(BaseModel):
    """生成回答请求"""
    query: str
    papers: List[Dict[str, Any]]
    min_score: int = 70


class GenerateAnswerResponse(BaseModel):
    """生成回答响应"""
    answer: str
    papers_used: int


class FeedbackRequest(BaseModel):
    """用户反馈请求"""
    query: str
    paper_id: str
    label: int  # 2=高度相关, 1=部分相关, -1=不相关, 0=未判断


class FeedbackResponse(BaseModel):
    """用户反馈响应"""
    success: bool
    message: str
