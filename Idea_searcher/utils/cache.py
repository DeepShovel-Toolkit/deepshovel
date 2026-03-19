#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
多后端缓存工具模块

支持多种缓存后端：
1. 内存缓存（默认，无需额外依赖）
2. SQLite缓存（持久化，轻量级）
3. Redis缓存（可选，需要Redis服务）
4. 文件系统缓存（简单但较慢）

如果Redis不可用，系统会自动降级到内存缓存。
"""

import json
import hashlib
import logging
import os
import time
import sqlite3
from typing import Optional, Dict, Any, Tuple, List
from collections import OrderedDict
from threading import Lock

logger = logging.getLogger(__name__)

# 缓存后端类型
CACHE_BACKEND_MEMORY = "memory"
CACHE_BACKEND_SQLITE = "sqlite"
CACHE_BACKEND_REDIS = "redis"
CACHE_BACKEND_FILE = "file"

# 全局缓存后端
_cache_backend: Optional[str] = None
_cache_instance: Any = None
_cache_lock = Lock()


# ==================== 内存缓存实现 ====================

class MemoryCache:
    """基于内存的LRU缓存实现（带TTL）"""
    
    def __init__(self, max_size: int = 1000):
        """
        初始化内存缓存
        
        Args:
            max_size: 最大缓存条目数
        """
        self.cache: OrderedDict = OrderedDict()
        self.expiry: Dict[str, float] = {}
        self.max_size = max_size
        self.lock = Lock()
    
    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """从缓存获取数据"""
        with self.lock:
            # 检查是否过期
            if key in self.expiry:
                if time.time() > self.expiry[key]:
                    # 已过期，删除
                    self.cache.pop(key, None)
                    self.expiry.pop(key, None)
                    return None
            
            if key in self.cache:
                # 移动到末尾（LRU）
                value = self.cache.pop(key)
                self.cache[key] = value
                return json.loads(value)
            return None
    
    async def set(self, key: str, value: Dict[str, Any], ttl: int = 1800) -> bool:
        """设置缓存"""
        try:
            json_value = json.dumps(value, ensure_ascii=False)
            with self.lock:
                # 如果超过最大大小，删除最旧的条目
                if len(self.cache) >= self.max_size and key not in self.cache:
                    # 删除最旧的条目（FIFO）
                    oldest_key = next(iter(self.cache))
                    self.cache.pop(oldest_key, None)
                    self.expiry.pop(oldest_key, None)
                
                self.cache[key] = json_value
                self.expiry[key] = time.time() + ttl
            return True
        except Exception as e:
            logger.warning(f"[内存缓存] 设置缓存失败: {str(e)}")
            return False
    
    async def delete(self, key: str) -> bool:
        """删除缓存"""
        with self.lock:
            self.cache.pop(key, None)
            self.expiry.pop(key, None)
        return True
    
    async def clear(self) -> int:
        """清空所有缓存"""
        with self.lock:
            count = len(self.cache)
            self.cache.clear()
            self.expiry.clear()
        return count


# ==================== SQLite缓存实现 ====================

class SQLiteCache:
    """
    基于SQLite的持久化缓存实现
    
    特性：
    - 持久化存储，进程重启后缓存保留
    - 自动清理过期条目
    - 使用WAL模式提升并发性能
    - 支持多进程访问（SQLite的WAL模式）
    - 自动监控数据库大小，达到阈值时自动清理
    """
    
    def __init__(self, db_path: str = "cache.db", max_size_mb: float = 64.0):
        """
        初始化SQLite缓存
        
        Args:
            db_path: SQLite数据库文件路径
            max_size_mb: 最大数据库大小（MB），默认64MB，超过此大小会触发清理
        """
        self.db_path = db_path
        self.max_size_bytes = int(max_size_mb * 1024 * 1024)  # 转换为字节
        self._cleanup_counter = 0  # 清理计数器
        self._init_db()
    
    def _get_connection(self):
        """
        获取数据库连接（使用WAL模式提升性能）
        
        WAL (Write-Ahead Logging) 模式的优势：
        - 更好的并发读取性能
        - 读操作不会阻塞写操作
        - 适合多进程/多线程场景
        """
        conn = sqlite3.connect(
            self.db_path,
            check_same_thread=False,
            timeout=5.0  # 连接超时5秒
        )
        # 启用WAL模式（提升并发性能）
        conn.execute("PRAGMA journal_mode=WAL")
        # 优化SQLite性能设置
        conn.execute("PRAGMA synchronous=NORMAL")  # 平衡性能和安全性
        conn.execute("PRAGMA cache_size=-64000")   # 64MB缓存
        conn.execute("PRAGMA temp_store=MEMORY")   # 临时表存储在内存
        return conn
    
    def _init_db(self):
        """初始化数据库表"""
        conn = self._get_connection()
        cursor = conn.cursor()
        # 主缓存表（用于搜索缓存等）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                expiry REAL NOT NULL,
                created_at REAL DEFAULT (julianday('now'))
            )
        """)
        # 创建过期时间索引（加速过期条目查询）
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_expiry ON cache(expiry)")
        # 创建创建时间索引（可选，用于统计）
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON cache(created_at)")
        
        # LLM总结缓存表（独立存储，更节省空间）
        # 只存储query_hash、answer文本和papers_used，不存储完整的papers数据
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS answer_cache (
                query_hash TEXT PRIMARY KEY,
                answer TEXT NOT NULL,
                papers_used INTEGER NOT NULL,
                expiry REAL NOT NULL,
                created_at REAL DEFAULT (julianday('now'))
            )
        """)
        # 创建过期时间索引（加速过期条目查询）
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_answer_expiry ON answer_cache(expiry)")
        # 创建创建时间索引（用于清理最旧的条目）
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_answer_created_at ON answer_cache(created_at)")
        
        conn.commit()
        conn.close()
        logger.info(f"[SQLite缓存] 数据库表已初始化: {self.db_path}")
    
    def _get_db_size(self) -> int:
        """
        获取数据库文件大小（字节）
        
        Returns:
            数据库文件大小（字节），如果文件不存在则返回0
        """
        try:
            if os.path.exists(self.db_path):
                return os.path.getsize(self.db_path)
            return 0
        except Exception as e:
            logger.warning(f"[SQLite缓存] 获取数据库大小失败: {str(e)}")
            return 0
    
    def _check_and_clean_if_needed(self):
        """
        检查数据库大小，如果超过阈值则清理缓存
        
        清理策略：
        1. 先清理过期条目
        2. 如果清理后仍超过阈值，清理最旧的条目（按创建时间）
        """
        try:
            db_size = self._get_db_size()
            db_size_mb = db_size / (1024 * 1024)
            
            if db_size >= self.max_size_bytes:
                logger.warning(
                    f"[SQLite缓存] ⚠️ 数据库大小已达到上限！"
                    f"当前大小: {db_size_mb:.2f}MB，上限: {self.max_size_bytes / (1024 * 1024):.2f}MB"
                )
                logger.info("[SQLite缓存] 开始清理缓存...")
                
                conn = self._get_connection()
                cursor = conn.cursor()
                
                # 第一步：清理过期条目（同时清理两个表）
                current_time = time.time()
                expired_count_cache = cursor.execute(
                    "DELETE FROM cache WHERE expiry < ?",
                    (current_time,)
                ).rowcount
                expired_count_answer = cursor.execute(
                    "DELETE FROM answer_cache WHERE expiry < ?",
                    (current_time,)
                ).rowcount
                expired_count = expired_count_cache + expired_count_answer
                conn.commit()
                
                # 检查清理后的大小
                conn.close()
                db_size_after_expired = self._get_db_size()
                db_size_after_expired_mb = db_size_after_expired / (1024 * 1024)
                
                if expired_count > 0:
                    logger.info(f"[SQLite缓存] 已清理 {expired_count} 个过期条目，当前大小: {db_size_after_expired_mb:.2f}MB")
                
                # 如果清理过期条目后仍超过阈值，清理最旧的条目
                if db_size_after_expired >= self.max_size_bytes:
                    logger.warning(
                        f"[SQLite缓存] 清理过期条目后仍超过上限 ({db_size_after_expired_mb:.2f}MB)，"
                        f"开始清理最旧的缓存条目..."
                    )
                    
                    conn = self._get_connection()
                    cursor = conn.cursor()
                    
                    # 计算需要删除多少条目才能降到阈值以下
                    # 估算：假设平均每个条目10KB，需要删除的条目数
                    excess_bytes = db_size_after_expired - self.max_size_bytes
                    estimated_entry_size = 10 * 1024  # 10KB per entry
                    entries_to_delete = max(100, int(excess_bytes / estimated_entry_size))  # 至少删除100条
                    
                    # 删除最旧的条目（按创建时间排序，同时清理两个表）
                    # 先从主缓存表删除
                    cache_deleted = cursor.execute("""
                        DELETE FROM cache 
                        WHERE key IN (
                            SELECT key FROM cache 
                            ORDER BY created_at ASC 
                            LIMIT ?
                        )
                    """, (entries_to_delete // 2,)).rowcount
                    
                    # 再从answer缓存表删除
                    answer_deleted = cursor.execute("""
                        DELETE FROM answer_cache 
                        WHERE query_hash IN (
                            SELECT query_hash FROM answer_cache 
                            ORDER BY created_at ASC 
                            LIMIT ?
                        )
                    """, (entries_to_delete // 2,)).rowcount
                    
                    deleted_old_count = cache_deleted + answer_deleted
                    conn.commit()
                    conn.close()
                    
                    # 检查最终大小
                    final_size = self._get_db_size()
                    final_size_mb = final_size / (1024 * 1024)
                    
                    logger.info(
                        f"[SQLite缓存] ✓ 已清理 {deleted_old_count} 个最旧的缓存条目，"
                        f"当前大小: {final_size_mb:.2f}MB"
                    )
                else:
                    logger.info(f"[SQLite缓存] ✓ 清理完成，当前大小: {db_size_after_expired_mb:.2f}MB（已低于上限）")
            else:
                # 记录当前大小（仅在接近阈值时记录）
                threshold_percent = (db_size / self.max_size_bytes) * 100
                if threshold_percent >= 80:  # 达到80%时记录警告
                    logger.warning(
                        f"[SQLite缓存] 数据库大小接近上限: {db_size_mb:.2f}MB / "
                        f"{self.max_size_bytes / (1024 * 1024):.2f}MB ({threshold_percent:.1f}%)"
                    )
        except Exception as e:
            logger.error(f"[SQLite缓存] 检查并清理缓存时发生错误: {str(e)}", exc_info=True)
    
    def _clean_expired(self):
        """
        清理过期条目（同时清理两个表）
        
        优化：使用批量删除，减少数据库操作次数
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            current_time = time.time()
            
            # 清理主缓存表的过期条目
            deleted_count_cache = cursor.execute(
                "DELETE FROM cache WHERE expiry < ?",
                (current_time,)
            ).rowcount
            
            # 清理answer缓存表的过期条目
            deleted_count_answer = cursor.execute(
                "DELETE FROM answer_cache WHERE expiry < ?",
                (current_time,)
            ).rowcount
            
            conn.commit()
            conn.close()
            
            total_deleted = deleted_count_cache + deleted_count_answer
            if total_deleted > 0:
                logger.debug(f"[SQLite缓存] 清理了 {total_deleted} 个过期条目（主缓存: {deleted_count_cache}, 回答缓存: {deleted_count_answer}）")
        except Exception as e:
            logger.warning(f"[SQLite缓存] 清理过期条目失败: {str(e)}")
    
    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """
        从缓存获取数据
        
        优化策略：
        - 定期清理过期条目（每20次查询清理一次，减少清理频率）
        - 使用参数化查询防止SQL注入
        - 自动检查过期时间
        """
        try:
            # 定期清理过期条目（每20次查询清理一次，减少数据库操作）
            self._cleanup_counter += 1
            if self._cleanup_counter >= 20:
                self._clean_expired()
                self._cleanup_counter = 0
            
            conn = self._get_connection()
            cursor = conn.cursor()
            current_time = time.time()
            cursor.execute(
                "SELECT value FROM cache WHERE key = ? AND expiry > ?",
                (key, current_time)
            )
            row = cursor.fetchone()
            conn.close()
            
            if row:
                logger.debug(f"[SQLite缓存] 缓存命中: {key[:20]}...")
                return json.loads(row[0])
            
            logger.debug(f"[SQLite缓存] 缓存未命中: {key[:20]}...")
            return None
        except Exception as e:
            logger.warning(f"[SQLite缓存] 读取缓存失败: {str(e)}")
            return None
    
    async def set(self, key: str, value: Dict[str, Any], ttl: int = 1800) -> bool:
        """
        设置缓存
        
        使用 INSERT OR REPLACE 确保键唯一性
        自动计算过期时间
        自动检查数据库大小，超过阈值时自动清理
        """
        try:
            # 在设置缓存前检查大小，如果超过阈值则清理
            self._check_and_clean_if_needed()
            
            json_value = json.dumps(value, ensure_ascii=False)
            expiry = time.time() + ttl
            
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO cache (key, value, expiry) VALUES (?, ?, ?)",
                (key, json_value, expiry)
            )
            conn.commit()
            conn.close()
            logger.debug(f"[SQLite缓存] 缓存已设置: {key[:20]}... (TTL: {ttl}s)")
            return True
        except Exception as e:
            logger.warning(f"[SQLite缓存] 设置缓存失败: {str(e)}")
            return False
    
    async def delete(self, key: str) -> bool:
        """删除指定缓存"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM cache WHERE key = ?", (key,))
            conn.commit()
            conn.close()
            logger.debug(f"[SQLite缓存] 缓存已删除: {key[:20]}...")
            return True
        except Exception as e:
            logger.warning(f"[SQLite缓存] 删除缓存失败: {str(e)}")
            return False
    
    async def clear(self) -> int:
        """清空所有缓存（包括主缓存和answer缓存）"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM cache")
            count_cache = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM answer_cache")
            count_answer = cursor.fetchone()[0]
            cursor.execute("DELETE FROM cache")
            cursor.execute("DELETE FROM answer_cache")
            conn.commit()
            conn.close()
            total_count = count_cache + count_answer
            logger.info(f"[SQLite缓存] 已清空所有缓存，共 {total_count} 条（主缓存: {count_cache}, 回答缓存: {count_answer}）")
            return total_count
        except Exception as e:
            logger.warning(f"[SQLite缓存] 清空缓存失败: {str(e)}")
            return 0
    
    async def get_answer_cache(self, query_hash: str) -> Optional[Dict[str, Any]]:
        """
        从answer缓存表获取LLM生成的总结
        
        Args:
            query_hash: 查询文本的MD5哈希值
            
        Returns:
            包含answer和papers_used的字典，如果不存在或已过期则返回None
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            current_time = time.time()
            cursor.execute(
                "SELECT answer, papers_used FROM answer_cache WHERE query_hash = ? AND expiry > ?",
                (query_hash, current_time)
            )
            row = cursor.fetchone()
            conn.close()
            
            if row:
                logger.debug(f"[SQLite缓存] Answer缓存命中: {query_hash[:16]}...")
                return {
                    "answer": row[0],
                    "papers_used": row[1]
                }
            
            logger.debug(f"[SQLite缓存] Answer缓存未命中: {query_hash[:16]}...")
            return None
        except Exception as e:
            logger.warning(f"[SQLite缓存] 读取answer缓存失败: {str(e)}")
            return None
    
    async def set_answer_cache(self, query_hash: str, answer: str, papers_used: int, ttl: int = 1800) -> bool:
        """
        设置answer缓存（LLM生成的总结）
        
        只存储必要的字段：query_hash, answer, papers_used
        不存储完整的papers数据，节省空间
        
        Args:
            query_hash: 查询文本的MD5哈希值
            answer: LLM生成的总结文本
            papers_used: 使用的论文数量
            ttl: 缓存过期时间（秒），默认1800秒（30分钟）
            
        Returns:
            是否设置成功
        """
        try:
            # 在设置缓存前检查大小，如果超过阈值则清理
            self._check_and_clean_if_needed()
            
            expiry = time.time() + ttl
            
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO answer_cache (query_hash, answer, papers_used, expiry) VALUES (?, ?, ?, ?)",
                (query_hash, answer, papers_used, expiry)
            )
            conn.commit()
            conn.close()
            logger.debug(f"[SQLite缓存] Answer缓存已设置: {query_hash[:16]}... (TTL: {ttl}s)")
            return True
        except Exception as e:
            logger.warning(f"[SQLite缓存] 设置answer缓存失败: {str(e)}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息（包括主缓存和answer缓存）
        
        Returns:
            包含缓存统计信息的字典
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            current_time = time.time()
            
            # 主缓存表统计
            cursor.execute("SELECT COUNT(*) FROM cache")
            cache_total = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM cache WHERE expiry > ?", (current_time,))
            cache_valid = cursor.fetchone()[0]
            cache_expired = cache_total - cache_valid
            
            # Answer缓存表统计
            cursor.execute("SELECT COUNT(*) FROM answer_cache")
            answer_total = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM answer_cache WHERE expiry > ?", (current_time,))
            answer_valid = cursor.fetchone()[0]
            answer_expired = answer_total - answer_valid
            
            # 总统计
            total_entries = cache_total + answer_total
            valid_entries = cache_valid + answer_valid
            expired_entries = cache_expired + answer_expired
            
            # 数据库文件大小
            db_size = 0
            if os.path.exists(self.db_path):
                db_size = os.path.getsize(self.db_path)
            
            conn.close()
            
            return {
                "backend": "sqlite",
                "db_path": self.db_path,
                "total_entries": total_entries,
                "valid_entries": valid_entries,
                "expired_entries": expired_entries,
                "cache_entries": {
                    "total": cache_total,
                    "valid": cache_valid,
                    "expired": cache_expired
                },
                "answer_cache_entries": {
                    "total": answer_total,
                    "valid": answer_valid,
                    "expired": answer_expired
                },
                "db_size_bytes": db_size,
                "db_size_mb": round(db_size / (1024 * 1024), 2)
            }
        except Exception as e:
            logger.warning(f"[SQLite缓存] 获取统计信息失败: {str(e)}")
            return {
                "backend": "sqlite",
                "error": str(e)
            }


# ==================== Redis缓存实现（可选）====================

class RedisCache:
    """Redis缓存实现（需要Redis服务）"""
    
    def __init__(self, redis_pool):
        self.redis_pool = redis_pool
    
    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """从缓存获取数据"""
        if not self.redis_pool:
            return None
        try:
            cached_data = await self.redis_pool.get(key)
            if cached_data:
                return json.loads(cached_data)
            return None
        except Exception as e:
            logger.warning(f"[Redis缓存] 读取缓存失败: {str(e)}")
            return None
    
    async def set(self, key: str, value: Dict[str, Any], ttl: int = 1800) -> bool:
        """设置缓存"""
        if not self.redis_pool:
            return False
        try:
            json_data = json.dumps(value, ensure_ascii=False)
            await self.redis_pool.setex(key, ttl, json_data)
            return True
        except Exception as e:
            logger.warning(f"[Redis缓存] 设置缓存失败: {str(e)}")
            return False
    
    async def delete(self, key: str) -> bool:
        """删除缓存"""
        if not self.redis_pool:
            return False
        try:
            await self.redis_pool.delete(key)
            return True
        except Exception as e:
            logger.warning(f"[Redis缓存] 删除缓存失败: {str(e)}")
            return False
    
    async def clear(self) -> int:
        """清空所有缓存（Redis需要模式匹配）"""
        # Redis清空需要模式匹配，这里返回0表示不支持
        return 0


# ==================== 公共接口 ====================

def generate_cache_key(query: str, top_k: int = 50) -> str:
    """
    生成缓存键
    
    缓存键格式: search:{query_hash}:k{top_k}
    使用查询文本的MD5哈希值，避免键过长
    
    Args:
        query: 查询文本
        top_k: 召回数量
        
    Returns:
        缓存键字符串
    """
    # 规范化查询文本（去除首尾空格，转为小写）
    normalized_query = query.strip().lower()
    query_hash = hashlib.md5(normalized_query.encode('utf-8')).hexdigest()
    return f"search:{query_hash}:k{top_k}"


def generate_answer_cache_key(query: str) -> str:
    """
    生成回答生成的缓存键
    
    缓存键格式: answer:{query_hash}
    只基于查询文本生成缓存键，因为相同的query会检索到相同的论文
    
    Args:
        query: 查询文本
        
    Returns:
        缓存键字符串
    """
    # 规范化查询文本（去除首尾空格，转为小写）
    normalized_query = query.strip().lower()
    query_hash = hashlib.md5(normalized_query.encode('utf-8')).hexdigest()
    
    return f"answer:{query_hash}"


def generate_answer_query_hash(query: str) -> str:
    """
    生成查询文本的MD5哈希值（用于answer缓存）
    
    Args:
        query: 查询文本
        
    Returns:
        MD5哈希值（32位十六进制字符串）
    """
    normalized_query = query.strip().lower()
    return hashlib.md5(normalized_query.encode('utf-8')).hexdigest()


async def init_cache(backend: Optional[str] = None, **kwargs) -> bool:
    """
    初始化缓存后端
    
    Args:
        backend: 缓存后端类型 ("memory", "sqlite", "redis", "auto")
                 如果为None，则自动选择（优先SQLite，否则内存缓存）
        **kwargs: 后端特定参数
            - memory: max_size (默认1000)
            - sqlite: db_path (默认"cache.db")
            - redis: host, port, db, password
    
    Returns:
        是否初始化成功
    """
    global _cache_backend, _cache_instance
    
    # 如果没有指定后端，自动选择
    if backend is None:
        backend = os.getenv("CACHE_BACKEND", "auto")
        if backend == "auto":
            # 自动模式：优先SQLite（无需额外服务），如果失败则使用内存缓存
            # 不尝试Redis，因为Redis需要额外服务，不适合作为默认选项
            backend = CACHE_BACKEND_SQLITE
    
    try:
        if backend == CACHE_BACKEND_MEMORY:
            max_size = kwargs.get("max_size", 1000)
            _cache_instance = MemoryCache(max_size=max_size)
            _cache_backend = CACHE_BACKEND_MEMORY
            logger.info(f"✓ 内存缓存已初始化（最大条目数: {max_size}）")
            return True
        
        elif backend == CACHE_BACKEND_SQLITE:
            db_path = kwargs.get("db_path", os.getenv("CACHE_DB_PATH", "cache.db"))
            # 从环境变量读取最大大小（MB），默认64MB
            max_size_mb = float(kwargs.get("max_size_mb", os.getenv("CACHE_MAX_SIZE_MB", "64.0")))
            try:
                _cache_instance = SQLiteCache(db_path=db_path, max_size_mb=max_size_mb)
                _cache_backend = CACHE_BACKEND_SQLITE
                logger.info(
                    f"✓ SQLite缓存已初始化（数据库: {db_path}，最大大小: {max_size_mb}MB）"
                )
                return True
            except Exception as e:
                logger.warning(f"SQLite缓存初始化失败，降级到内存缓存: {str(e)}")
                return await init_cache(CACHE_BACKEND_MEMORY, **kwargs)
        
        elif backend == CACHE_BACKEND_REDIS:
            # 尝试导入Redis
            try:
                import aioredis
            except ImportError:
                logger.warning("aioredis未安装，无法使用Redis缓存，降级到内存缓存")
                return await init_cache(CACHE_BACKEND_MEMORY, **kwargs)
            
            # 初始化Redis连接
            host = kwargs.get("host", os.getenv("REDIS_HOST", "localhost"))
            port = kwargs.get("port", int(os.getenv("REDIS_PORT", "6379")))
            db = kwargs.get("db", int(os.getenv("REDIS_DB", "0")))
            password = kwargs.get("password", os.getenv("REDIS_PASSWORD"))
            
            try:
                redis_pool = await aioredis.from_url(
                    f"redis://{host}:{port}/{db}",
                    password=password,
                    decode_responses=True,
                    encoding="utf-8"
                )
                await redis_pool.ping()
                _cache_instance = RedisCache(redis_pool)
                _cache_backend = CACHE_BACKEND_REDIS
                logger.info(f"✓ Redis缓存已初始化: {host}:{port}/{db}")
                return True
            except Exception as e:
                logger.warning(f"Redis连接失败，降级到内存缓存: {str(e)}")
                return await init_cache(CACHE_BACKEND_MEMORY, **kwargs)
        
        else:
            logger.warning(f"未知的缓存后端: {backend}，使用内存缓存")
            return await init_cache(CACHE_BACKEND_MEMORY, **kwargs)
    
    except Exception as e:
        logger.error(f"缓存初始化失败: {str(e)}")
        return False


async def get_cache(key: str) -> Optional[Dict[str, Any]]:
    """
    从缓存获取数据
    
    Args:
        key: 缓存键
        
    Returns:
        缓存的数据，如果不存在则返回 None
    """
    if _cache_instance is None:
        # 自动初始化（使用内存缓存）
        await init_cache(CACHE_BACKEND_MEMORY)
    
    if _cache_instance:
        return await _cache_instance.get(key)
    return None


async def set_cache(
    key: str,
    data: Dict[str, Any],
    ttl: int = 1800  # 默认30分钟
) -> bool:
    """
    设置缓存
    
    Args:
        key: 缓存键
        data: 要缓存的数据
        ttl: 过期时间（秒），默认30分钟
        
    Returns:
        是否设置成功
    """
    if _cache_instance is None:
        # 自动初始化（使用内存缓存）
        await init_cache(CACHE_BACKEND_MEMORY)
    
    if _cache_instance:
        return await _cache_instance.set(key, data, ttl)
    return False


async def delete_cache(key: str) -> bool:
    """
    删除缓存
    
    Args:
        key: 缓存键
        
    Returns:
        是否删除成功
    """
    if _cache_instance is None:
        return False
    
    if _cache_instance:
        return await _cache_instance.delete(key)
    return False


async def clear_search_cache() -> int:
    """
    清除搜索相关的所有缓存
    
    Returns:
        清除的缓存数量
    """
    if _cache_instance is None:
        return 0
    
    if _cache_instance:
        return await _cache_instance.clear()
    return 0


async def get_answer_cache(query: str) -> Optional[Dict[str, Any]]:
    """
    获取LLM生成的总结缓存
    
    对于SQLite缓存，使用独立的answer_cache表（更节省空间）
    对于其他缓存后端，使用原来的方式（通过键前缀区分）
    
    Args:
        query: 查询文本
        
    Returns:
        包含answer和papers_used的字典，如果不存在或已过期则返回None
    """
    if _cache_instance is None:
        await init_cache(CACHE_BACKEND_MEMORY)
    
    if not _cache_instance:
        logger.warning("[缓存] 缓存实例未初始化，无法获取answer缓存")
        return None
    
    # 规范化查询（与generate_answer_query_hash保持一致：strip + lower）
    # 注意：generate_answer_query_hash内部会做strip().lower()，所以这里也要保持一致
    normalized_query = query.strip().lower()
    query_hash = generate_answer_query_hash(normalized_query)
    cache_key = generate_answer_cache_key(normalized_query)
    
    logger.debug(f"[缓存] 尝试获取answer缓存 - query: {normalized_query[:50]}..., hash: {query_hash[:16]}..., backend: {_cache_backend}")
    
    # 对于SQLite缓存，使用专门的answer_cache表方法
    if _cache_backend == CACHE_BACKEND_SQLITE:
        result = await _cache_instance.get_answer_cache(query_hash)
        if result:
            logger.info(f"[缓存] ✓ SQLite answer缓存命中: {normalized_query[:50]}...")
        else:
            logger.debug(f"[缓存] ✗ SQLite answer缓存未命中: {normalized_query[:50]}...")
        return result
    
    # 对于其他缓存后端（内存、Redis），使用原来的方式
    result = await _cache_instance.get(cache_key)
    if result:
        logger.info(f"[缓存] ✓ {_cache_backend} answer缓存命中: {normalized_query[:50]}...")
    else:
        logger.debug(f"[缓存] ✗ {_cache_backend} answer缓存未命中: {normalized_query[:50]}...")
    return result


async def set_answer_cache(query: str, answer: str, papers_used: int, ttl: int = 1800) -> bool:
    """
    设置LLM生成的总结缓存
    
    对于SQLite缓存，使用独立的answer_cache表（只存储必要的字段，更节省空间）
    对于其他缓存后端，使用原来的方式（通过键前缀区分）
    
    Args:
        query: 查询文本
        answer: LLM生成的总结文本
        papers_used: 使用的论文数量
        ttl: 缓存过期时间（秒），默认1800秒（30分钟）
        
    Returns:
        是否设置成功
    """
    if _cache_instance is None:
        await init_cache(CACHE_BACKEND_MEMORY)
    
    if not _cache_instance:
        logger.warning("[缓存] 缓存实例未初始化，无法设置answer缓存")
        return False
    
    # 规范化查询（与generate_answer_query_hash保持一致：strip + lower）
    # 注意：generate_answer_query_hash内部会做strip().lower()，所以这里也要保持一致
    normalized_query = query.strip().lower()
    query_hash = generate_answer_query_hash(normalized_query)
    cache_key = generate_answer_cache_key(normalized_query)
    
    logger.debug(f"[缓存] 尝试设置answer缓存 - query: {normalized_query[:50]}..., hash: {query_hash[:16]}..., backend: {_cache_backend}")
    
    # 对于SQLite缓存，使用专门的answer_cache表方法
    if _cache_backend == CACHE_BACKEND_SQLITE:
        success = await _cache_instance.set_answer_cache(query_hash, answer, papers_used, ttl)
        if success:
            logger.info(f"[缓存] ✓ SQLite answer缓存已设置: {normalized_query[:50]}... (TTL: {ttl}s)")
        else:
            logger.warning(f"[缓存] ✗ SQLite answer缓存设置失败: {normalized_query[:50]}...")
        return success
    
    # 对于其他缓存后端（内存、Redis），使用原来的方式
    result = {
        "answer": answer,
        "papers_used": papers_used
    }
    success = await _cache_instance.set(cache_key, result, ttl)
    if success:
        logger.info(f"[缓存] ✓ {_cache_backend} answer缓存已设置: {normalized_query[:50]}... (TTL: {ttl}s)")
    else:
        logger.warning(f"[缓存] ✗ {_cache_backend} answer缓存设置失败: {normalized_query[:50]}...")
    return success


async def close_cache():
    """关闭缓存连接"""
    global _cache_instance, _cache_backend
    
    if _cache_backend == CACHE_BACKEND_REDIS and _cache_instance:
        try:
            await _cache_instance.redis_pool.close()
            logger.info("✓ Redis缓存连接已关闭")
        except Exception as e:
            logger.warning(f"关闭Redis连接时出现警告: {str(e)}")
    
    _cache_instance = None
    _cache_backend = None


# ==================== 兼容性接口（保持向后兼容）====================

# 为了保持向后兼容，提供Redis相关的函数（但实际使用当前缓存后端）
async def init_redis(**kwargs):
    """初始化Redis（兼容性函数，实际会尝试Redis或降级到内存缓存）"""
    return await init_cache(CACHE_BACKEND_REDIS, **kwargs)


async def close_redis():
    """关闭Redis（兼容性函数）"""
    await close_cache()
