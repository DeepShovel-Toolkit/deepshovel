#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
分数归一化工具函数
"""

import numpy as np
from typing import List


def normalize_scores(scores: List[float], method: str = "min_max") -> List[float]:
    """
    归一化分数列表
    
    Args:
        scores: 原始分数列表
        method: 归一化方法，"min_max" 或 "z_score"
        
    Returns:
        归一化后的分数列表
    """
    if not scores:
        return []
    
    scores = np.array(scores, dtype=np.float32)
    
    if method == "min_max":
        # Min-Max 归一化到 [0, 1]
        min_score = np.min(scores)
        max_score = np.max(scores)
        if max_score == min_score:
            # 所有分数相同，返回全 1.0
            return [1.0] * len(scores)
        normalized = (scores - min_score) / (max_score - min_score)
        return normalized.tolist()
    elif method == "z_score":
        # Z-score 归一化
        mean_score = np.mean(scores)
        std_score = np.std(scores)
        if std_score == 0:
            # 标准差为 0，返回全 0.5
            return [0.5] * len(scores)
        normalized = (scores - mean_score) / std_score
        # 将 Z-score 映射到 [0, 1] 区间
        normalized = (normalized - np.min(normalized)) / (np.max(normalized) - np.min(normalized) + 1e-8)
        return normalized.tolist()
    else:
        raise ValueError(f"不支持的归一化方法: {method}")


def normalize_distances(distances: List[float], metric_type: str = "COSINE", method: str = "min_max") -> List[float]:
    """
    归一化距离列表（距离越小越好，需要转换为相似度分数）
    
    Args:
        distances: 距离列表
        metric_type: 距离度量类型，"L2", "IP", "COSINE"
        method: 归一化方法，"min_max" 或 "z_score"
        
    Returns:
        归一化后的相似度分数列表（值越大越好）
    """
    if not distances:
        return []
    
    distances = np.array(distances, dtype=np.float32)
    
    # 对于 COSINE 距离，已经是相似度（值越大越好），但可能需要转换
    if metric_type == "COSINE":
        # COSINE 距离通常已经是相似度，直接归一化
        return normalize_scores(distances.tolist(), method)
    elif metric_type == "IP":
        # IP (内积) 值越大越好，直接归一化
        return normalize_scores(distances.tolist(), method)
    else:
        # L2 距离，值越小越好，需要转换为相似度
        # 使用 1 / (1 + distance) 或 max_distance - distance
        if method == "min_max":
            max_dist = np.max(distances)
            min_dist = np.min(distances)
            if max_dist == min_dist:
                return [1.0] * len(distances)
            # 转换为相似度：相似度 = 1 - 归一化距离
            normalized_dist = (distances - min_dist) / (max_dist - min_dist + 1e-8)
            similarity = 1.0 - normalized_dist
            return similarity.tolist()
        else:
            # z_score 方法
            mean_dist = np.mean(distances)
            std_dist = np.std(distances)
            if std_dist == 0:
                return [1.0] * len(distances)
            normalized_dist = (distances - mean_dist) / std_dist
            # 映射到 [0, 1] 并转换为相似度
            normalized_dist = (normalized_dist - np.min(normalized_dist)) / (np.max(normalized_dist) - np.min(normalized_dist) + 1e-8)
            similarity = 1.0 - normalized_dist
            return similarity.tolist()

