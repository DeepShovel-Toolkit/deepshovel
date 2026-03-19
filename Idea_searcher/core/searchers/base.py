#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
检索器抽象基类
定义检索器的通用接口，遵循依赖倒置原则
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
import logging

logger = logging.getLogger(__name__)


class BaseSearcher(ABC):
    """
    检索器抽象基类
    
    所有检索器都应该继承这个类并实现其抽象方法
    """
    
    def __init__(self, *args, **kwargs):
        """初始化检索器"""
        self._connected = False
        logger.info(f"初始化 {self.__class__.__name__}")
    
    @abstractmethod
    def connect(self) -> None:
        """
        连接到检索服务
        
        Raises:
            ConnectionError: 连接失败时抛出
        """
        pass
    
    @abstractmethod
    def disconnect(self) -> None:
        """断开与检索服务的连接"""
        pass
    
    @abstractmethod
    def search(
        self,
        query: str,
        top_k: int = 10,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        执行检索
        
        Args:
            query: 查询文本或查询向量
            top_k: 返回结果数量
            **kwargs: 其他检索参数
            
        Returns:
            检索结果列表，每个结果是一个字典
            
        Raises:
            RuntimeError: 检索失败时抛出
        """
        pass
    
    @abstractmethod
    async def search_async(
        self,
        query: str,
        top_k: int = 10,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        异步检索
        
        Args:
            query: 查询文本或查询向量
            top_k: 返回结果数量
            **kwargs: 其他检索参数
            
        Returns:
            检索结果列表
        """
        pass
    
    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self._connected
    
    def validate_query(self, query: str) -> bool:
        """
        验证查询是否有效
        
        Args:
            query: 查询文本
            
        Returns:
            True if valid, False otherwise
        """
        if not query or not isinstance(query, str):
            return False
        if not query.strip():
            return False
        return True
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取检索器统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "searcher_type": self.__class__.__name__,
            "connected": self._connected,
        }
    
    def __enter__(self):
        """支持上下文管理器"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """支持上下文管理器"""
        self.disconnect()
        return False


class SearchResult:
    """
    检索结果封装类
    提供统一的结果访问接口
    """
    
    def __init__(
        self,
        doc_id: str,
        score: float,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.id = doc_id
        self.score = score
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "score": self.score,
            **self.metadata
        }
    
    def __repr__(self) -> str:
        return f"SearchResult(id={self.id}, score={self.score:.4f})"


class SearchException(Exception):
    """检索相关异常基类"""
    pass


class ConnectionException(SearchException):
    """连接异常"""
    pass


class QueryException(SearchException):
    """查询异常"""
    pass


class TimeoutException(SearchException):
    """超时异常"""
    pass

