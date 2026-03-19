#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
统一配置管理模块
使用 pydantic BaseSettings 实现类型安全的配置管理
支持环境变量、.env文件
"""

import os
from typing import Optional, List
from pydantic import BaseSettings, Field, validator


class ESSettings(BaseSettings):
    """Elasticsearch 配置"""
    host: str = Field(default="localhost", env="ES_HOST")
    port: int = Field(default=9200, env="ES_PORT")
    index_name: str = Field(
        default="idea_searcher.youqi_rag.20250411",
        env="ES_INDEX_NAME"
    )
    timeout: int = Field(default=30, env="ES_TIMEOUT")
    
    class Config:
        env_prefix = "ES_"


class MilvusSettings(BaseSettings):
    """Milvus 配置"""
    host: str = Field(default="localhost", env="MILVUS_HOST")
    port: int = Field(default=19530, env="MILVUS_PORT")
    collection_name: str = Field(
        default="idea_searcher_youqi",
        env="MILVUS_COLLECTION_NAME"
    )
    dimension: int = Field(default=768, env="MILVUS_DIMENSION")
    metric_type: str = Field(default="L2", env="MILVUS_METRIC_TYPE")
    timeout: int = Field(default=30, env="MILVUS_TIMEOUT")
    
    class Config:
        env_prefix = "MILVUS_"


class APISettings(BaseSettings):
    """向量化API配置"""
    base_url: str = Field(
        default="https://api.acemap.cn/v1",
        env="API_BASE_URL"
    )
    api_key: Optional[str] = Field(default=None, env="API_KEY")
    embed_model: str = Field(
        default="qwen3-embedding:4b",
        env="EMBED_MODEL"
    )
    gen_model: str = Field(
        default="qwen3:4b",
        env="GEN_MODEL"
    )
    
    @validator("api_key")
    def validate_api_key(cls, v):
        if not v:
            raise ValueError(
                "API_KEY is required. Please set API_KEY environment variable."
            )
        return v
    
    class Config:
        env_prefix = "API_"


class RerankerSettings(BaseSettings):
    """Reranker配置"""
    enabled: bool = Field(default=True, env="RERANKER_ENABLED")
    base_url: str = Field(
        default="https://api.acemap.cn",
        env="RERANKER_BASE_URL"
    )
    api_key: Optional[str] = Field(default=None, env="RERANKER_API_KEY")
    model: str = Field(
        default="OpenSciLM/OpenScholar_Reranker",
        env="RERANKER_MODEL"
    )
    top_n: int = Field(default=10, env="RERANKER_TOP_N")
    max_tokens: int = Field(default=512, env="RERANKER_MAX_TOKENS")
    score_threshold: float = Field(default=-999, env="RERANKER_SCORE_THRESHOLD")
    
    @validator("api_key")
    def validate_api_key(cls, v):
        # 尝试从其他环境变量获取
        if not v:
            v = os.getenv("ACEMAP_API_KEY")
        if not v:
            raise ValueError(
                "RERANKER_API_KEY is required. "
                "Please set RERANKER_API_KEY or ACEMAP_API_KEY environment variable."
            )
        return v
    
    class Config:
        env_prefix = "RERANKER_"


class SearchSettings(BaseSettings):
    """检索策略配置"""
    # Query长度阈值
    short_query_threshold: int = Field(default=6, env="SHORT_QUERY_THRESHOLD")
    long_query_threshold: int = Field(default=12, env="LONG_QUERY_THRESHOLD")
    
    # 短query召回量
    short_es_topk: int = Field(default=30, env="SHORT_ES_TOPK")
    short_milvus_topk: int = Field(default=10, env="SHORT_MILVUS_TOPK")
    
    # 中等query召回量
    medium_es_topk: int = Field(default=25, env="MEDIUM_ES_TOPK")
    medium_milvus_topk: int = Field(default=15, env="MEDIUM_MILVUS_TOPK")
    
    # 长query召回量
    long_es_topk: int = Field(default=20, env="LONG_ES_TOPK")
    long_milvus_topk: int = Field(default=20, env="LONG_MILVUS_TOPK")
    
    # 默认返回数量
    default_top_k: int = Field(default=20, env="DEFAULT_TOP_K")
    
    class Config:
        env_prefix = "SEARCH_"


class CacheSettings(BaseSettings):
    """缓存配置"""
    backend: str = Field(default="auto", env="CACHE_BACKEND")
    # auto: 自动选择 (优先SQLite, 否则内存)
    # memory: 内存缓存
    # sqlite: SQLite缓存
    # redis: Redis缓存
    
    ttl: int = Field(default=1800, env="CACHE_TTL")  # 30分钟
    
    # SQLite配置
    sqlite_db_path: str = Field(default="cache.db", env="CACHE_DB_PATH")
    sqlite_max_size_mb: float = Field(default=64.0, env="CACHE_MAX_SIZE_MB")
    
    # Redis配置
    redis_host: str = Field(default="localhost", env="REDIS_HOST")
    redis_port: int = Field(default=6379, env="REDIS_PORT")
    redis_db: int = Field(default=0, env="REDIS_DB")
    redis_password: Optional[str] = Field(default=None, env="REDIS_PASSWORD")
    
    class Config:
        env_prefix = "CACHE_"


class ServerSettings(BaseSettings):
    """服务器配置"""
    host: str = Field(default="0.0.0.0", env="SERVER_HOST")
    port: int = Field(default=5000, env="SERVER_PORT")
    reload: bool = Field(default=False, env="SERVER_RELOAD")
    workers: int = Field(default=1, env="SERVER_WORKERS")
    
    # CORS配置
    cors_origins: List[str] = Field(
        default=["*"],
        env="CORS_ORIGINS"
    )
    
    @validator("cors_origins", pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    class Config:
        env_prefix = "SERVER_"


class LogSettings(BaseSettings):
    """日志配置"""
    level: str = Field(default="INFO", env="LOG_LEVEL")
    dir: str = Field(default="logs", env="LOG_DIR")
    file: str = Field(default="search_hybrid.log", env="LOG_FILE")
    max_bytes: int = Field(default=10*1024*1024, env="LOG_MAX_BYTES")  # 10MB
    backup_count: int = Field(default=5, env="LOG_BACKUP_COUNT")
    
    class Config:
        env_prefix = "LOG_"


class Settings(BaseSettings):
    """全局配置 - 聚合所有子配置"""
    
    # 应用信息
    app_name: str = "Idea Searcher API"
    app_version: str = "2.0.0"
    
    # 子配置
    es: ESSettings = ESSettings()
    milvus: MilvusSettings = MilvusSettings()
    api: APISettings = APISettings()
    reranker: RerankerSettings = RerankerSettings()
    search: SearchSettings = SearchSettings()
    cache: CacheSettings = CacheSettings()
    server: ServerSettings = ServerSettings()
    log: LogSettings = LogSettings()
    
    # 开发模式
    debug: bool = Field(default=False, env="DEBUG")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 创建日志目录
        os.makedirs(self.log.dir, exist_ok=True)


# 全局配置实例 (单例)
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    获取全局配置实例 (单例模式)
    
    Returns:
        Settings: 配置实例
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> Settings:
    """
    重新加载配置 (主要用于测试)
    
    Returns:
        Settings: 新的配置实例
    """
    global _settings
    _settings = Settings()
    return _settings


# 便捷导出
__all__ = [
    "Settings",
    "ESSettings",
    "MilvusSettings",
    "APISettings",
    "RerankerSettings",
    "SearchSettings",
    "CacheSettings",
    "ServerSettings",
    "LogSettings",
    "get_settings",
    "reload_settings",
]

