import React, { useEffect, useState, useMemo } from 'react';
import { SimilarPaper, SimilarPapersResult } from '../types';
import { getSimilarPapers } from '../services/geminiService';
import { cleanKeywords } from '../utils/highlightText';

interface SimilarPapersModalProps {
  paperId: string;
  paperTitle: string;
  isOpen: boolean;
  onClose: () => void;
}

const SimilarPapersModal: React.FC<SimilarPapersModalProps> = ({
  paperId,
  paperTitle,
  isOpen,
  onClose,
}) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<SimilarPapersResult | null>(null);

  useEffect(() => {
    if (isOpen && paperId) {
      fetchSimilarPapers();
    }
  }, [isOpen, paperId]);

  const fetchSimilarPapers = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getSimilarPapers({ paperId, topK: 10 });
      setResult(data);
    } catch (err) {
      setError('Failed to fetch similar papers. Please try again.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-black/50 backdrop-blur-sm transition-opacity"
        onClick={onClose}
      />
      
      {/* Modal */}
      <div className="flex min-h-full items-center justify-center p-4">
        <div 
          className="relative w-full max-w-3xl bg-white rounded-2xl shadow-2xl overflow-hidden"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header */}
          <div className="bg-gradient-to-r from-blue-600 to-indigo-600 px-6 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-white/20 rounded-lg">
                  <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-lg font-bold text-white">Similar Papers</h2>
                  <p className="text-sm text-white/80 truncate max-w-md" title={paperTitle}>
                    Based on: {paperTitle}
                  </p>
                </div>
              </div>
              <button
                onClick={onClose}
                className="p-2 hover:bg-white/20 rounded-lg transition-colors"
              >
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>

          {/* Content */}
          <div className="p-6 max-h-[60vh] overflow-y-auto">
            {loading && (
              <div className="flex flex-col items-center justify-center py-12">
                <div className="animate-spin rounded-full h-10 w-10 border-4 border-blue-500 border-t-transparent mb-4"></div>
                <p className="text-slate-500">Finding similar papers...</p>
              </div>
            )}

            {error && (
              <div className="flex flex-col items-center justify-center py-12">
                <div className="p-3 bg-red-100 rounded-full mb-4">
                  <svg className="w-8 h-8 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <p className="text-red-600 font-medium">{error}</p>
                <button
                  onClick={fetchSimilarPapers}
                  className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  Try Again
                </button>
              </div>
            )}

            {!loading && !error && result && (
              <div className="space-y-4">
                {result.papers.length === 0 ? (
                  <div className="text-center py-12">
                    <div className="p-3 bg-slate-100 rounded-full inline-block mb-4">
                      <svg className="w-8 h-8 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                    </div>
                    <p className="text-slate-500">No similar papers found.</p>
                  </div>
                ) : (
                  <>
                    <p className="text-sm text-slate-500 mb-4">
                      Found {result.papers.length} similar papers based on semantic similarity
                    </p>
                    {result.papers.map((paper, index) => (
                      <SimilarPaperCard key={paper.id} paper={paper} rank={index + 1} />
                    ))}
                  </>
                )}
              </div>
            )}
          </div>

          {/* Footer */}
          <div className="px-6 py-4 bg-slate-50 border-t border-slate-200">
            <div className="flex items-center justify-between">
              <p className="text-xs text-slate-400">
                Similarity based on vector embeddings
              </p>
              <button
                onClick={onClose}
                className="px-4 py-2 bg-slate-200 text-slate-700 rounded-lg hover:bg-slate-300 transition-colors font-medium"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// 相似论文卡片组件
const SimilarPaperCard: React.FC<{ paper: SimilarPaper; rank: number }> = ({ paper, rank }) => {
  const [isAbstractExpanded, setIsAbstractExpanded] = useState(false);
  const [isKeywordsExpanded, setIsKeywordsExpanded] = useState(false);

  // 相似度分数颜色
  const getScoreColor = (score: number) => {
    if (score >= 80) return 'bg-green-100 text-green-700 border-green-200';
    if (score >= 60) return 'bg-blue-100 text-blue-700 border-blue-200';
    if (score >= 40) return 'bg-amber-100 text-amber-700 border-amber-200';
    return 'bg-slate-100 text-slate-600 border-slate-200';
  };

  // 检查是否有有效的 DOI
  const hasValidDOI = paper.doi && paper.doi.trim() !== '';
  
  // 构建 DOI 链接
  const getDoiUrl = (doi: string): string => {
    const cleanDoi = doi.trim();
    if (cleanDoi.startsWith('https://doi.org/')) return cleanDoi;
    if (cleanDoi.startsWith('doi.org/')) return `https://${cleanDoi}`;
    return `https://doi.org/${cleanDoi}`;
  };

  // 清理关键词（去除单引号等）
  const cleanedKeywords = useMemo(() => cleanKeywords(paper.keywords || []), [paper.keywords]);
  
  // 关键词显示数量
  const KEYWORDS_VISIBLE = 5;
  const hasMoreKeywords = cleanedKeywords.length > KEYWORDS_VISIBLE;
  const displayKeywords = isKeywordsExpanded 
    ? cleanedKeywords 
    : cleanedKeywords.slice(0, KEYWORDS_VISIBLE);

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4 hover:shadow-md transition-shadow">
      <div className="flex items-start gap-4">
        {/* 排名 */}
        <div className="flex-shrink-0 w-8 h-8 bg-slate-100 rounded-full flex items-center justify-center">
          <span className="text-sm font-bold text-slate-600">#{rank}</span>
        </div>

        <div className="flex-1 min-w-0">
          {/* 标题和相似度 */}
          <div className="flex items-start justify-between gap-3 mb-2">
            {hasValidDOI ? (
              <a
                href={getDoiUrl(paper.doi!)}
                target="_blank"
                rel="noopener noreferrer"
                className="font-semibold text-slate-800 leading-snug hover:text-blue-600 transition-colors"
              >
                {paper.title || 'Untitled'}
              </a>
            ) : (
              <h3 className="font-semibold text-slate-800 leading-snug">
                {paper.title || 'Untitled'}
              </h3>
            )}
            <span className={`flex-shrink-0 px-2.5 py-1 rounded-full text-xs font-bold border ${getScoreColor(paper.similarityScore)}`}>
              {paper.similarityScore}%
            </span>
          </div>

          {/* 作者和年份 */}
          <div className="flex flex-wrap items-center gap-2 text-sm text-slate-500 mb-2">
            {paper.authors && paper.authors.length > 0 && (
              <span className="truncate max-w-xs">
                {paper.authors.slice(0, 3).join(', ')}
                {paper.authors.length > 3 && ` +${paper.authors.length - 3}`}
              </span>
            )}
            {paper.year && (
              <>
                <span className="text-slate-300">•</span>
                <span>{paper.year}</span>
              </>
            )}
            {paper.journal && (
              <>
                <span className="text-slate-300">•</span>
                <span className="truncate max-w-xs italic">{paper.journal}</span>
              </>
            )}
          </div>

          {/* 摘要 */}
          {paper.abstract && (
            <div className="mt-2">
              <p className={`text-sm text-slate-600 leading-relaxed ${!isAbstractExpanded ? 'line-clamp-2' : ''}`}>
                {paper.abstract}
              </p>
              {paper.abstract.length > 200 && (
                <button
                  onClick={() => setIsAbstractExpanded(!isAbstractExpanded)}
                  className="text-xs text-blue-600 hover:text-blue-800 mt-1 font-medium"
                >
                  {isAbstractExpanded ? 'Show less' : 'Show more'}
                </button>
              )}
            </div>
          )}

          {/* 关键词 */}
          {cleanedKeywords.length > 0 && (
            <div className="mt-3">
              <div className="flex flex-wrap gap-1.5 items-center">
                {displayKeywords.map((keyword, idx) => (
                  <span
                    key={idx}
                    className="px-2 py-0.5 bg-amber-50 text-amber-700 text-xs rounded-full border border-amber-200"
                  >
                    {keyword}
                  </span>
                ))}
                {hasMoreKeywords && !isKeywordsExpanded && (
                  <button
                    onClick={() => setIsKeywordsExpanded(true)}
                    className="px-2 py-0.5 bg-slate-100 text-slate-600 text-xs rounded-full hover:bg-slate-200 transition-colors cursor-pointer border border-slate-200"
                  >
                    +{cleanedKeywords.length - KEYWORDS_VISIBLE} more
                  </button>
                )}
                {isKeywordsExpanded && hasMoreKeywords && (
                  <button
                    onClick={() => setIsKeywordsExpanded(false)}
                    className="px-2 py-0.5 bg-slate-100 text-slate-600 text-xs rounded-full hover:bg-slate-200 transition-colors cursor-pointer border border-slate-200"
                  >
                    Show less
                  </button>
                )}
              </div>
            </div>
          )}

          {/* 底部信息 */}
          <div className="flex items-center gap-4 mt-3 pt-3 border-t border-slate-100">
            {paper.citationCount > 0 && (
              <span className="text-xs text-slate-500 flex items-center gap-1">
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                {paper.citationCount} citations
              </span>
            )}
            {hasValidDOI && (
              <a
                href={getDoiUrl(paper.doi!)}
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs text-blue-600 hover:text-blue-800 flex items-center gap-1 max-w-[200px]"
                title={paper.doi}
              >
                <svg className="w-3.5 h-3.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                </svg>
                <span className="truncate">{paper.doi}</span>
              </a>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default SimilarPapersModal;

