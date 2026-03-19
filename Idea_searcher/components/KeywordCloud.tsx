import React, { useMemo, useState } from 'react';
import { KeywordDistribution } from '../types';
import { cleanKeyword } from '../utils/highlightText';

interface KeywordCloudProps {
  keywords: KeywordDistribution[];
  maxKeywords?: number;
}

// 默认显示的关键词数量（折叠状态）
const DEFAULT_VISIBLE_COUNT = 12;

const KeywordCloud: React.FC<KeywordCloudProps> = ({ keywords, maxKeywords = 25 }) => {
  const [isExpanded, setIsExpanded] = useState(false);
  // 计算关键词大小和颜色
  const processedKeywords = useMemo(() => {
    if (!keywords || keywords.length === 0) return [];
    
    // 取前 maxKeywords 个关键词
    const topKeywords = keywords.slice(0, maxKeywords);
    
    // 获取最大和最小计数
    const counts = topKeywords.map(k => k.count);
    const maxCount = Math.max(...counts);
    const minCount = Math.min(...counts);
    const range = maxCount - minCount || 1;
    
    // 颜色梯度：从浅到深的琥珀色系
    const colorClasses = [
      'bg-amber-50 text-amber-600 border-amber-200',
      'bg-amber-100 text-amber-700 border-amber-300',
      'bg-amber-200 text-amber-800 border-amber-400',
      'bg-amber-300 text-amber-900 border-amber-500',
      'bg-amber-400 text-white border-amber-500',
    ];
    
    // 字体大小类
    const sizeClasses = [
      'text-xs px-2 py-0.5',
      'text-xs px-2.5 py-1',
      'text-sm px-3 py-1',
      'text-sm px-3.5 py-1.5 font-medium',
      'text-base px-4 py-1.5 font-semibold',
    ];
    
    return topKeywords.map(keyword => {
      // 计算归一化的权重 (0-1)
      const normalizedWeight = (keyword.count - minCount) / range;
      
      // 根据权重选择颜色和大小索引 (0-4)
      const index = Math.min(4, Math.floor(normalizedWeight * 5));
      
      return {
        ...keyword,
        colorClass: colorClasses[index],
        sizeClass: sizeClasses[index],
        weight: normalizedWeight,
      };
    });
  }, [keywords, maxKeywords]);
  
  // 打乱顺序让词云看起来更自然
  const shuffledKeywords = useMemo(() => {
    const shuffled = [...processedKeywords];
    for (let i = shuffled.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
    }
    return shuffled;
  }, [processedKeywords]);
  
  // 计算当前要显示的关键词
  const visibleKeywords = useMemo(() => {
    if (isExpanded) {
      return shuffledKeywords;
    }
    return shuffledKeywords.slice(0, DEFAULT_VISIBLE_COUNT);
  }, [shuffledKeywords, isExpanded]);

  const hasMore = shuffledKeywords.length > DEFAULT_VISIBLE_COUNT;
  const hiddenCount = shuffledKeywords.length - DEFAULT_VISIBLE_COUNT;

  if (!keywords || keywords.length === 0) {
    return (
      <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
        <div className="flex items-center gap-2 mb-3">
          <svg className="w-4 h-4 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
          </svg>
          <h3 className="text-sm font-semibold text-slate-700">Keyword Cloud</h3>
        </div>
        <div className="text-sm text-slate-400 text-center py-4">
          No keywords available
        </div>
      </div>
    );
  }
  
  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-amber-500"></span>
          <h3 className="text-sm font-semibold text-slate-700">Keyword Cloud</h3>
        </div>
        <span className="text-xs text-slate-400">
          {keywords.length} keywords
        </span>
      </div>
      
      <div className="flex flex-wrap gap-1.5 justify-center items-center">
        {visibleKeywords.map((keyword, index) => {
          const cleanedKeyword = cleanKeyword(keyword.keyword); // 清理关键词（去除单引号等）
          return (
            <span
              key={index}
              className={`inline-flex items-center rounded-full border transition-all duration-200 hover:scale-105 cursor-default ${keyword.colorClass} ${keyword.sizeClass}`}
              title={`${cleanedKeyword}: ${keyword.count} papers`}
            >
              {cleanedKeyword}
            </span>
          );
        })}
      </div>
      
      {/* 展开/收起按钮 */}
      {hasMore && (
        <div className="mt-3 text-center">
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="inline-flex items-center gap-1 text-xs font-medium text-amber-600 hover:text-amber-800 transition-colors"
          >
            {isExpanded ? (
              <>
                <span>Show less</span>
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
                </svg>
              </>
            ) : (
              <>
                <span>+{hiddenCount} more</span>
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </>
            )}
          </button>
        </div>
      )}
    </div>
  );
};

export default KeywordCloud;

