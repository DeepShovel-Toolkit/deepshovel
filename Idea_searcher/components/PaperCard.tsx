import React, { useState, useMemo } from 'react';
import { Paper } from '../types';
import { BrainIcon } from './Icons';
import { highlightText, cleanKeywords } from '../utils/highlightText';
import SimilarPapersModal from './SimilarPapersModal';
import { submitFeedback } from '../services/geminiService';

interface PaperCardProps {
  paper: Paper;
  searchQuery?: string;
}

const PaperCard: React.FC<PaperCardProps> = ({ paper, searchQuery = '' }) => {
  // 摘要展开/收起状态
  const [isAbstractExpanded, setIsAbstractExpanded] = useState(false);
  // 关键词展开/收起状态
  const [isKeywordsExpanded, setIsKeywordsExpanded] = useState(false);
  // 相似论文弹窗状态
  const [isSimilarModalOpen, setIsSimilarModalOpen] = useState(false);
  // 用户反馈状态：2=高度相关, 1=部分相关, -1=不相关, null=未选择
  const [selectedFeedback, setSelectedFeedback] = useState<number | null>(null);
  // 反馈提交状态
  const [isSubmittingFeedback, setIsSubmittingFeedback] = useState(false);
  
  // 判断是否显示分数还是 "Related"
  const isLowRelevance = paper.relevanceScore < 10;
  
  // 判断摘要是否被截断（简单判断：如果摘要超过一定长度，认为可能被截断）
  // line-clamp-3 大约显示 150-200 字符，我们设置一个阈值
  const ABSTRACT_PREVIEW_LENGTH = 200;
  const isAbstractTruncated = paper.abstract && paper.abstract.length > ABSTRACT_PREVIEW_LENGTH;
  
  // Determine color based on relevance for the badge
  // 低相关性使用灰色，高相关性根据分数使用不同颜色
  const scoreColor = isLowRelevance ? 'bg-slate-100 text-slate-600' :
                     paper.relevanceScore > 85 ? 'bg-emerald-100 text-emerald-800' :
                     paper.relevanceScore > 65 ? 'bg-amber-100 text-amber-800' : 
                     'bg-slate-100 text-slate-600';
  
  // 检查是否有有效的 DOI
  const hasValidDOI = paper.doi && paper.doi.trim() !== '';
  
  // 构建 DOI 链接（确保格式正确）
  const getDoiUrl = (doi: string): string => {
    const cleanDoi = doi.trim();
    // 如果 DOI 已经包含 https://doi.org/，直接返回
    if (cleanDoi.startsWith('https://doi.org/')) {
      return cleanDoi;
    }
    // 如果 DOI 已经包含 doi.org/，添加 https://
    if (cleanDoi.startsWith('doi.org/')) {
      return `https://${cleanDoi}`;
    }
    // 否则添加 https://doi.org/ 前缀
    return `https://doi.org/${cleanDoi}`;
  };

  // 处理用户反馈
  const handleFeedback = async (label: number) => {
    // 如果点击的是已选中的反馈，不重复提交
    if (selectedFeedback === label) {
      return;
    }

    // 如果没有查询词，无法保存反馈
    if (!searchQuery || !searchQuery.trim()) {
      console.warn('无法保存反馈：缺少查询词');
      return;
    }

    setIsSubmittingFeedback(true);
    setSelectedFeedback(label);

    try {
      await submitFeedback({
        query: searchQuery.trim(),
        paperId: paper.id,
        label: label
      });
      console.log(`反馈已保存: paperId=${paper.id}, label=${label}`);
    } catch (error) {
      console.error('保存反馈失败:', error);
      // 如果保存失败，恢复之前的状态
      setSelectedFeedback(null);
      alert('保存反馈失败，请稍后重试');
    } finally {
      setIsSubmittingFeedback(false);
    }
  };

  return (
    <div className="group relative bg-white rounded-xl p-5 border border-slate-200 shadow-sm hover:shadow-md transition-all duration-200 hover:border-amber-200">
      <div className="flex justify-between items-start mb-2">
        <div className="flex flex-wrap gap-2 items-center text-xs font-medium text-slate-500 uppercase tracking-wide">
          <span className="bg-slate-100 px-2 py-1 rounded-md text-slate-600">{paper.type}</span>
          <span>{paper.year}</span>
          <span className="text-slate-300">•</span>
          <span className="text-amber-700 font-semibold">{paper.journal}</span>
        </div>
        <div className={`px-2 py-1 rounded-full text-xs font-bold ${scoreColor}`}>
          {isLowRelevance ? 'Related' : `${paper.relevanceScore}% Match`}
        </div>
      </div>

      {hasValidDOI ? (
        <a
          href={getDoiUrl(paper.doi!)}
          target="_blank"
          rel="noopener noreferrer"
          className="text-lg font-bold text-slate-900 mb-2 leading-tight group-hover:text-amber-700 transition-colors mt-2 block cursor-pointer hover:underline"
          title={`View paper on DOI: ${paper.doi}`}
        >
          {highlightText(paper.title, searchQuery)}
        </a>
      ) : (
        <h3 className="text-lg font-bold text-slate-900 mb-2 leading-tight group-hover:text-amber-700 transition-colors mt-2">
          {highlightText(paper.title, searchQuery)}
        </h3>
      )}
      
      <p className="text-sm text-slate-600 mb-4 line-clamp-2">
        {paper.authors.join(', ')}
      </p>

      {/* Semantic Insight Section - The Core Feature */}
      <div className="bg-indigo-50/50 rounded-lg p-3 mb-4 border border-indigo-100/50">
        <div className="flex items-start gap-2">
          <BrainIcon className="w-4 h-4 text-indigo-500 mt-0.5 shrink-0" />
          <p className="text-sm text-indigo-900 leading-relaxed">
            <span className="font-semibold text-indigo-700">Semantic Insight: </span>
            {paper.semanticInsight}
          </p>
        </div>
      </div>

      <div className="mb-4">
        <p className={`text-sm text-slate-500 leading-relaxed ${!isAbstractExpanded ? 'line-clamp-3' : ''}`}>
          {paper.abstract ? highlightText(paper.abstract, searchQuery) : 'No abstract available.'}
        </p>
        {isAbstractTruncated && (
          <button
            onClick={() => setIsAbstractExpanded(!isAbstractExpanded)}
            className="mt-2 text-sm font-medium text-blue-600 hover:text-blue-800 transition-colors flex items-center gap-1"
          >
            {isAbstractExpanded ? (
              <>
                <span>Show less</span>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
                </svg>
              </>
            ) : (
              <>
                <span>Show more</span>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </>
            )}
          </button>
        )}
      </div>

      {/* Keywords Section */}
      {paper.keywords && paper.keywords.length > 0 && (() => {
        // 清理关键词（去除单引号等）
        const cleanedKeywords = useMemo(() => cleanKeywords(paper.keywords || []), [paper.keywords]);
        
        if (cleanedKeywords.length === 0) {
          return null; // 如果清理后没有关键词，不显示
        }
        
        // 默认一行显示的关键词数量（根据平均关键词长度调整）
        const KEYWORDS_PER_LINE = 5;
        const hasMoreKeywords = cleanedKeywords.length > KEYWORDS_PER_LINE;
        const displayKeywords = isKeywordsExpanded ? cleanedKeywords : cleanedKeywords.slice(0, KEYWORDS_PER_LINE);
        const hiddenCount = cleanedKeywords.length - KEYWORDS_PER_LINE;
        
        return (
          <div className="mb-4">
            <div className="flex items-center gap-2 mb-2">
              <svg className="w-4 h-4 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
              </svg>
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Keywords</span>
            </div>
            <div className={`flex gap-1.5 items-center ${isKeywordsExpanded ? 'flex-wrap' : 'flex-nowrap overflow-hidden'}`}>
              {displayKeywords.map((keyword, index) => (
                <span
                  key={index}
                  className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-amber-50 text-amber-700 border border-amber-200 hover:bg-amber-100 transition-colors cursor-default whitespace-nowrap flex-shrink-0"
                >
                  {keyword}
                </span>
              ))}
              {hasMoreKeywords && !isKeywordsExpanded && (
                <button
                  onClick={() => setIsKeywordsExpanded(true)}
                  className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-slate-100 text-slate-600 hover:bg-slate-200 hover:text-slate-800 transition-colors cursor-pointer border border-slate-200 whitespace-nowrap flex-shrink-0"
                >
                  +{hiddenCount} more
                </button>
              )}
              {isKeywordsExpanded && hasMoreKeywords && (
                <button
                  onClick={() => setIsKeywordsExpanded(false)}
                  className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-slate-100 text-slate-600 hover:bg-slate-200 hover:text-slate-800 transition-colors cursor-pointer border border-slate-200 whitespace-nowrap flex-shrink-0"
                >
                  Show less
                </button>
              )}
            </div>
          </div>
        );
      })()}

      {/* 用户反馈区域 */}
      {searchQuery && searchQuery.trim() && (
        <div className="mb-4 pt-4 border-t border-slate-100">
          <div className="flex items-center gap-2 mb-2">
            <svg className="w-4 h-4 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">相关性反馈</span>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => handleFeedback(2)}
              disabled={isSubmittingFeedback}
              className={`flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors border ${
                selectedFeedback === 2
                  ? 'bg-emerald-100 text-emerald-700 border-emerald-300'
                  : 'bg-slate-50 text-slate-600 border-slate-200 hover:bg-emerald-50 hover:text-emerald-600 hover:border-emerald-200'
              } ${isSubmittingFeedback ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
              title="高度相关"
            >
              <svg className="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20">
                <path d="M2 10.5a1.5 1.5 0 113 0v6a1.5 1.5 0 01-3 0v-6zM6 10.333v5.834a1.5 1.5 0 001.5 1.5h1a1.5 1.5 0 001.5-1.5v-5.834a1.5 1.5 0 00-1.5-1.5h-1a1.5 1.5 0 00-1.5 1.5zM14.5 9a1.5 1.5 0 00-1.5 1.5v5a1.5 1.5 0 001.5 1.5h1a1.5 1.5 0 001.5-1.5v-5a1.5 1.5 0 00-1.5-1.5h-1zM18 8a1.5 1.5 0 011.5 1.5v6a1.5 1.5 0 01-3 0v-6A1.5 1.5 0 0118 8z" />
              </svg>
              <span>高度相关</span>
            </button>
            <button
              onClick={() => handleFeedback(1)}
              disabled={isSubmittingFeedback}
              className={`flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors border ${
                selectedFeedback === 1
                  ? 'bg-amber-100 text-amber-700 border-amber-300'
                  : 'bg-slate-50 text-slate-600 border-slate-200 hover:bg-amber-50 hover:text-amber-600 hover:border-amber-200'
              } ${isSubmittingFeedback ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
              title="部分相关"
            >
              <svg className="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20">
                <path d="M2 10.5a1.5 1.5 0 113 0v6a1.5 1.5 0 01-3 0v-6zM6 10.333v5.834a1.5 1.5 0 001.5 1.5h1a1.5 1.5 0 001.5-1.5v-5.834a1.5 1.5 0 00-1.5-1.5h-1a1.5 1.5 0 00-1.5 1.5zM14.5 9a1.5 1.5 0 00-1.5 1.5v5a1.5 1.5 0 001.5 1.5h1a1.5 1.5 0 001.5-1.5v-5a1.5 1.5 0 00-1.5-1.5h-1z" />
              </svg>
              <span>部分相关</span>
            </button>
            <button
              onClick={() => handleFeedback(-1)}
              disabled={isSubmittingFeedback}
              className={`flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors border ${
                selectedFeedback === -1
                  ? 'bg-red-100 text-red-700 border-red-300'
                  : 'bg-slate-50 text-slate-600 border-slate-200 hover:bg-red-50 hover:text-red-600 hover:border-red-200'
              } ${isSubmittingFeedback ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
              title="不相关"
            >
              <svg className="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
              </svg>
              <span>不相关</span>
            </button>
          </div>
        </div>
      )}

      <div className="flex items-center justify-between mt-4 pt-4 border-t border-slate-100 gap-3" style={{ flexWrap: 'nowrap', width: '100%', overflow: 'hidden' }}>
        <div className="flex items-center gap-3" style={{ flexShrink: 0 }}>
          <div className="flex items-center gap-2 text-xs text-slate-500 font-medium">
             <span className="text-slate-400 whitespace-nowrap">
               Cited by
             </span>
             <span className="bg-slate-100 px-1.5 py-0.5 rounded text-slate-700 border border-slate-200 whitespace-nowrap">
               {paper.citationCount}
             </span>
          </div>
          {/* Find Similar Button */}
          <button
            onClick={() => setIsSimilarModalOpen(true)}
            className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium bg-blue-50 text-blue-600 hover:bg-blue-100 hover:text-blue-700 transition-colors border border-blue-200"
            title="Find similar papers"
          >
            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
            </svg>
            <span>Similar Paper</span>
          </button>
        </div>
        {hasValidDOI && (
          <div className="flex items-center gap-1 text-xs text-slate-500" style={{ flexShrink: 0, minWidth: 0, maxWidth: '50%' }}>
            <span className="text-slate-400 whitespace-nowrap" style={{ flexShrink: 0 }}>DOI:</span>
            <a
              href={getDoiUrl(paper.doi!)}
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:text-blue-800 hover:underline"
              title={`View paper on DOI: ${paper.doi}`}
              style={{ 
                textDecoration: 'none',
                whiteSpace: 'nowrap',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                display: 'inline-block',
                maxWidth: '100%'
              }}
            >
              {paper.doi}
            </a>
          </div>
        )}
      </div>

      {/* Similar Papers Modal */}
      <SimilarPapersModal
        paperId={paper.id}
        paperTitle={paper.title}
        isOpen={isSimilarModalOpen}
        onClose={() => setIsSimilarModalOpen(false)}
      />
    </div>
  );
};

export default PaperCard;