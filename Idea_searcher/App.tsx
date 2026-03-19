import React, { useState, useCallback, useEffect, useMemo, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import { searchPapers, SearchParams, generateAnswer, GenerateAnswerParams } from './services/geminiService';
import { Paper, SearchStats, SearchStatus, QueryInfo, PaginationInfo, SearchResult, KeywordDistribution } from './types';
import Analytics from './components/Analytics';
import AnalyticsSkeleton from './components/AnalyticsSkeleton';
import PaperCard from './components/PaperCard';
import SpiralWordCloud from './components/SpiralWordCloud';
import KeywordCloudSkeleton from './components/KeywordCloudSkeleton';
import { DropIcon, SearchIcon, ChevronRight, DownloadIcon } from './components/Icons';
import { exportToCSV, exportToJSON } from './utils/exportUtils';

type SortOption = 'relevance' | 'year' | 'citations';

// 每页显示数量
const PAGE_SIZE = 10;
// 总召回数量（用于 reranker）
const TOP_K = 50;

function App() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResult | null>(null);
  const [status, setStatus] = useState<SearchStatus>(SearchStatus.IDLE);
  const [error, setError] = useState<string | null>(null);
  const [sortBy, setSortBy] = useState<SortOption>('relevance');
  const [translatedQuery, setTranslatedQuery] = useState<string>('');
  const [isEditingTranslation, setIsEditingTranslation] = useState(false);
  const [yearRange, setYearRange] = useState<[number, number]>([1900, new Date().getFullYear()]);
  const [minCitations, setMinCitations] = useState<number>(0);
  
  // 分页状态
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [pagination, setPagination] = useState<PaginationInfo | null>(null);
  
  // 保存当前搜索的查询词（用于分页时保持一致）
  const currentSearchQueryRef = useRef<string>('');
  // 保存当前搜索的论文列表（用于生成回答）
  const currentPapersRef = useRef<Paper[]>([]);
  
  // 保存初始筛选值，用于reset
  const initialYearRangeRef = useRef<[number, number]>([1900, new Date().getFullYear()]);
  const initialMinCitationsRef = useRef<number>(0);

  // 渐进式加载：分离论文数据和统计数据的加载状态
  // 论文先显示，统计信息延迟加载
  const [isStatsReady, setIsStatsReady] = useState(false);
  const statsTimeoutRef = useRef<number | null>(null);
  
  // 加载进度相关状态
  const [loadingProgress, setLoadingProgress] = useState<number>(0);
  const [loadingStep, setLoadingStep] = useState<string>('初始化搜索...');
  const progressIntervalRef = useRef<number | null>(null);
  const progressStartTimeRef = useRef<number | null>(null);
  
  // 生成回答相关状态
  const [answer, setAnswer] = useState<string>('');
  const [isGeneratingAnswer, setIsGeneratingAnswer] = useState(false);
  const [answerError, setAnswerError] = useState<string | null>(null);
  const [papersUsed, setPapersUsed] = useState<number>(0);
  const [isAnswerExpanded, setIsAnswerExpanded] = useState(false);

  // 生成回答的函数
  const generateAnswerForQuery = useCallback(async (queryText: string, papers: Paper[]) => {
    setIsGeneratingAnswer(true);
    setAnswerError(null);
    setAnswer('');
    
    try {
      const params: GenerateAnswerParams = {
        query: queryText,
        papers: papers,
        minScore: 70
      };
      
      const result = await generateAnswer(params);
      setAnswer(result.answer);
      setPapersUsed(result.papers_used);
    } catch (err) {
      console.error("Failed to generate answer:", err);
      setAnswerError("Failed to generate answer. Please try again.");
      setAnswer('');
      setPapersUsed(0);
    } finally {
      setIsGeneratingAnswer(false);
    }
  }, []);

  const handleSearch = useCallback(async (
    e?: React.FormEvent, 
    overrideQuery?: string, 
    useTranslatedQuery?: boolean,
    page: number = 1
  ) => {
    if (e) e.preventDefault();
    const q = overrideQuery || query;
    
    // 如果使用翻译后的查询，检查翻译查询是否有效
    if (useTranslatedQuery) {
      if (!translatedQuery || !translatedQuery.trim()) {
        return; // 如果没有翻译查询，不执行搜索
      }
    } else {
      if (!q.trim()) return;
    }

    setStatus(SearchStatus.LOADING);
    setError(null);
    
    // 初始化加载进度
    setLoadingProgress(0);
    setLoadingStep('初始化搜索...');
    progressStartTimeRef.current = Date.now();
    
    // 清除之前的进度定时器
    if (progressIntervalRef.current) {
      clearInterval(progressIntervalRef.current);
    }
    
    // 启动模拟进度更新
    progressIntervalRef.current = window.setInterval(() => {
      if (progressStartTimeRef.current) {
        const elapsed = Date.now() - progressStartTimeRef.current;
        const estimatedTotal = 3000; // 估计总时间3秒
        
        // 根据时间计算进度（最多到95%，等待实际完成）
        let progress = Math.min(95, Math.floor((elapsed / estimatedTotal) * 95));
        
        // 根据进度更新步骤描述
        if (progress < 20) {
          setLoadingStep('正在解析查询语义...');
        } else if (progress < 40) {
          setLoadingStep('正在检索相关文献...');
        } else if (progress < 60) {
          setLoadingStep('正在计算相关性分数...');
        } else if (progress < 80) {
          setLoadingStep('正在排序和筛选结果...');
        } else {
          setLoadingStep('正在准备最终结果...');
        }
        
        setLoadingProgress(progress);
      }
    }, 100); // 每100ms更新一次
    
    // 重置统计信息加载状态
    setIsStatsReady(false);
    if (statsTimeoutRef.current) {
      clearTimeout(statsTimeoutRef.current);
    }
    
    // 如果使用翻译后的查询，将翻译后的查询设置到主查询框
    if (useTranslatedQuery) {
      setQuery(translatedQuery.trim()); // 将编辑后的英文查询替换到输入框
    } else {
      setQuery(q); // Ensure UI reflects the query being searched if clicked from examples
    }
    setIsEditingTranslation(false);

    try {
      // 如果使用翻译后的查询，使用翻译后的查询进行搜索
      const searchQuery = useTranslatedQuery ? translatedQuery.trim() : q.trim();
      
      // 保存当前搜索查询词
      currentSearchQueryRef.current = searchQuery;
      
      // 构建搜索参数（包含分页）
      const searchParams: SearchParams = {
        query: searchQuery,
        page: page,
        pageSize: PAGE_SIZE,
        topK: TOP_K
      };
      
      // 更新加载步骤
      setLoadingStep('正在获取搜索结果...');
      
      const data = await searchPapers(searchParams);
      
      // 清除进度定时器
      if (progressIntervalRef.current) {
        clearInterval(progressIntervalRef.current);
        progressIntervalRef.current = null;
      }
      
      // 完成进度
      setLoadingProgress(100);
      setLoadingStep('搜索完成！');
      
      // 短暂延迟后切换到成功状态（让用户看到100%）
      setTimeout(() => {
        // 立即设置论文数据和状态（优先显示论文列表）
        setResults(data);
        setStatus(SearchStatus.SUCCESS);
        setLoadingProgress(0);
        setLoadingStep('');
      }, 300);
      
      // 保存当前论文列表（用于生成回答）
      currentPapersRef.current = data.papers || [];
      
      // 更新分页状态
      if (data.pagination) {
        setPagination(data.pagination);
        setCurrentPage(data.pagination.page);
      }
      
      // 更新翻译后的查询状态
      if (data.queryInfo?.isTranslated && data.queryInfo.translatedQuery) {
        setTranslatedQuery(data.queryInfo.translatedQuery);
      } else {
        setTranslatedQuery('');
      }
      
      // 延迟加载统计信息（使用 requestIdleCallback 或 setTimeout）
      // 让论文列表先渲染完成，再渲染统计图表
      const loadStats = () => {
        setIsStatsReady(true);
      };
      
      if ('requestIdleCallback' in window) {
        // 使用 requestIdleCallback 在浏览器空闲时渲染统计信息
        (window as any).requestIdleCallback(loadStats, { timeout: 300 });
      } else {
        // 降级方案：使用 setTimeout
        statsTimeoutRef.current = window.setTimeout(loadStats, 100);
      }
      
      // 不再自动生成回答，改为用户手动触发
      // 清空之前的回答状态，确保不会自动调用大模型
      setAnswer('');
      setPapersUsed(0);
      setIsAnswerExpanded(false);
      setAnswerError(null);
    } catch (err) {
      // 清除进度定时器
      if (progressIntervalRef.current) {
        clearInterval(progressIntervalRef.current);
        progressIntervalRef.current = null;
      }
      setLoadingProgress(0);
      setLoadingStep('');
      setError("Failed to retrieve semantic results. Please try again.");
      setStatus(SearchStatus.ERROR);
    }
  }, [query, translatedQuery]);

  // 处理分页变化
  const handlePageChange = useCallback((newPage: number) => {
    if (newPage < 1 || (pagination && newPage > pagination.totalPages)) {
      return;
    }
    
    // 滚动到页面顶部
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    // 使用保存的搜索查询词进行分页查询
    handleSearch(undefined, currentSearchQueryRef.current, false, newPage);
  }, [handleSearch, pagination]);

  // 当结果更新时，同步翻译查询状态
  useEffect(() => {
    if (results?.queryInfo?.isTranslated && results.queryInfo.translatedQuery) {
      setTranslatedQuery(results.queryInfo.translatedQuery);
    } else {
      setTranslatedQuery('');
    }
  }, [results]);

  // 清理 timeout 和 interval
  useEffect(() => {
    return () => {
      if (statsTimeoutRef.current) {
        clearTimeout(statsTimeoutRef.current);
      }
      if (progressIntervalRef.current) {
        clearInterval(progressIntervalRef.current);
      }
    };
  }, []);

  // Specific, long-form queries for O&G context
  const exampleQueries = [
    "The impact of human activity on Holocene vegetation in the northern Golan Heights",
    "Gas diffusion scaling exponent in porous media percolation threshold",
    "Temperature-related agroclimatic indices trends in Poland 1951–2010"
  ];

  // 排序函数
  const sortPapers = (papers: Paper[], sortOption: SortOption): Paper[] => {
    const sorted = [...papers]; // 创建副本以避免直接修改原数组
    
    switch (sortOption) {
      case 'year':
        // 按年份降序（最新的在前），没有年份的排在最后
        return sorted.sort((a, b) => {
          const yearA = a.year;
          const yearB = b.year;
          // 如果两个都没有年份，保持原顺序
          if (!yearA && !yearB) return 0;
          // 如果只有 a 没有年份，a 排在后面
          if (!yearA) return 1;
          // 如果只有 b 没有年份，b 排在后面
          if (!yearB) return -1;
          // 都有年份，按年份降序
          return yearB - yearA;
        });
      
      case 'citations':
        // 按引用数降序（引用最多的在前），没有引用数的排在最后
        return sorted.sort((a, b) => {
          const citationsA = a.citationCount;
          const citationsB = b.citationCount;
          // 如果两个都没有引用数，保持原顺序
          if (citationsA === undefined && citationsB === undefined) return 0;
          // 如果只有 a 没有引用数，a 排在后面
          if (citationsA === undefined) return 1;
          // 如果只有 b 没有引用数，b 排在后面
          if (citationsB === undefined) return -1;
          // 都有引用数，按引用数降序
          return citationsB - citationsA;
        });
      
      case 'relevance':
      default:
        // 按相关性分数降序（最相关的在前）
        return sorted.sort((a, b) => {
          const scoreA = a.relevanceScore || 0;
          const scoreB = b.relevanceScore || 0;
          return scoreB - scoreA; // 降序
        });
    }
  };

  // 获取排序后的论文列表
  const sortedPapers = results ? sortPapers(results.papers, sortBy) : [];

  // 计算年份范围（从结果数据中动态获取）
  const availableYearRange = useMemo((): [number, number] => {
    if (!results || results.papers.length === 0) {
      return [1900, new Date().getFullYear()];
    }
    
    const years = results.papers
      .map(p => p.year)
      .filter((year): year is number => year !== undefined);
    
    if (years.length === 0) {
      return [1900, new Date().getFullYear()];
    }
    
    const minYear = Math.min(...years);
    const maxYear = Math.max(...years);
    return [minYear, maxYear];
  }, [results]);

  // 筛选函数：根据年份范围和引用数过滤论文
  const filterPapers = (papers: Paper[]): Paper[] => {
    return papers.filter(paper => {
      // 年份筛选：如果论文没有年份，则排除
      if (paper.year) {
        if (paper.year < yearRange[0] || paper.year > yearRange[1]) {
          return false;
        }
      } else {
        return false;
      }
      
      // 引用数筛选
      const citations = paper.citationCount ?? 0;
      if (citations < minCitations) {
        return false;
      }
      
      return true;
    });
  };

  // 获取筛选后的论文列表
  const filteredPapers = results ? filterPapers(sortedPapers) : [];

  // 当结果更新时，重置筛选范围并保存初始值
  useEffect(() => {
    if (results && results.papers.length > 0) {
      const [minYear, maxYear] = availableYearRange;
      setYearRange([minYear, maxYear]);
      setMinCitations(0);
      // 保存初始值用于reset
      initialYearRangeRef.current = [minYear, maxYear];
      initialMinCitationsRef.current = 0;
    }
  }, [results, availableYearRange]);

  // Reset筛选功能
  const handleResetFilters = () => {
    setYearRange(initialYearRangeRef.current);
    setMinCitations(initialMinCitationsRef.current);
  };

  // 处理排序选项变化
  const handleSortChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const value = e.target.value;
    if (value === 'Semantic Relevance') {
      setSortBy('relevance');
    } else if (value === 'Year (Newest)') {
      setSortBy('year');
    } else if (value === 'Citations') {
      setSortBy('citations');
    }
  };

  // 导出功能相关状态
  const [showExportMenu, setShowExportMenu] = useState(false);
  const exportMenuRef = useRef<HTMLDivElement>(null);

  // 处理导出
  const handleExport = (format: 'csv' | 'json') => {
    if (filteredPapers.length === 0) {
      alert('没有可导出的论文数据');
      return;
    }

    const queryText = currentSearchQueryRef.current || query;
    const filename = `papers_${queryText.substring(0, 20).replace(/[^a-zA-Z0-9]/g, '_')}`;

    if (format === 'csv') {
      exportToCSV(filteredPapers, filename);
    } else {
      exportToJSON(filteredPapers, filename, true, {
        query: queryText,
        totalPapers: filteredPapers.length,
        filters: {
          yearRange: yearRange,
          minCitations: minCitations,
          sortBy: sortBy
        }
      });
    }

    setShowExportMenu(false);
  };

  // 点击外部关闭导出菜单
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (exportMenuRef.current && !exportMenuRef.current.contains(event.target as Node)) {
        setShowExportMenu(false);
      }
    };

    if (showExportMenu) {
      document.addEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [showExportMenu]);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 font-sans selection:bg-amber-100 selection:text-amber-900">
      {/* Navbar - Full Width */}
      <header className="sticky top-0 z-50 bg-slate-900 border-b border-slate-800 shadow-lg">
        <div className="w-full px-6 lg:px-12 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2 cursor-pointer group" onClick={() => { setResults(null); setQuery(''); setStatus(SearchStatus.IDLE); }}>
            <div className="bg-amber-500 p-1.5 rounded-lg group-hover:bg-amber-400 transition-colors">
              <DropIcon className="w-5 h-5 text-white" />
            </div>
            <span className="text-xl font-bold text-white tracking-tight">
              Idea<span className="text-amber-500">Searcher</span>
            </span>
            <span className="ml-2 text-xs bg-slate-800 text-slate-400 px-2 py-0.5 rounded border border-slate-700">
              O&G Semantic
            </span>
          </div>
          
          <div className="hidden md:flex items-center gap-6 text-sm text-slate-300">
            {/* Replaced Analytics with Deep Research (Coming Soon) */}
            <div className="group relative flex items-center gap-2 cursor-not-allowed opacity-60 hover:opacity-100 transition-opacity" title="This feature is currently under development">
              <span className="w-2 h-2 rounded-full bg-indigo-500 animate-pulse"></span>
              <span className="font-medium hover:text-indigo-400 transition-colors">Deep Research</span>
              <span className="ml-1 text-[10px] bg-slate-800 text-slate-400 px-1.5 py-0.5 rounded border border-slate-700">Coming Soon</span>
            </div>
            <div className="w-8 h-8 rounded-full bg-slate-700 flex items-center justify-center text-xs font-bold text-white border border-slate-600 hover:border-amber-500 transition-colors cursor-pointer">
              JS
            </div>
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 relative">
        {/* Decorative Grid Background */}
        <div className="absolute inset-0 pointer-events-none opacity-[0.02]" 
             style={{ backgroundImage: 'linear-gradient(#000 1px, transparent 1px), linear-gradient(90deg, #000 1px, transparent 1px)', backgroundSize: '40px 40px' }}>
        </div>
        
        {/* Search Hero */}
        <div className={`relative transition-all duration-500 ease-in-out ${status === SearchStatus.IDLE ? 'mt-12 mb-12' : 'mb-8'}`}>
          {status === SearchStatus.IDLE && (
            <div className="mb-24 text-center space-y-4">
              <h1 className="text-4xl md:text-5xl font-extrabold text-slate-900 tracking-tight">
                Idea Searcher for <span className="text-transparent bg-clip-text bg-gradient-to-r from-amber-600 to-amber-500">Oil & Gas</span>
              </h1>
            </div>
          )}

          {/* Expanded Search Bar Container */}
          <form onSubmit={(e) => handleSearch(e)} className={`relative mx-auto transition-all duration-500 ${status === SearchStatus.IDLE ? 'max-w-4xl' : 'max-w-full'}`}>
            <div className="relative group">
              <div className="absolute inset-y-0 left-0 pl-5 flex items-center pointer-events-none">
                <SearchIcon className={`w-6 h-6 transition-colors ${status === SearchStatus.IDLE ? 'text-slate-400' : 'text-amber-500'}`} />
              </div>
              
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Enter an oil & gas–related question"
                className={`block w-full pl-14 pr-32 py-5 rounded-2xl border-0 ring-1 ring-inset ring-slate-200 placeholder:text-slate-400 focus:ring-2 focus:ring-amber-500 text-base transition-shadow shadow-lg ${
                  status === SearchStatus.IDLE ? 'bg-white shadow-xl' : 'bg-white shadow-sm'
                }`}
                autoComplete="off"
              />
              
              <div className="absolute right-3 top-2.5 bottom-2.5">
                <button
                  type="submit"
                  className="h-full bg-slate-900 hover:bg-slate-800 text-white px-6 rounded-xl text-base font-medium transition-colors shadow-md flex items-center gap-2"
                  disabled={status === SearchStatus.LOADING}
                >
                  {status === SearchStatus.LOADING ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                      Processing...
                    </>
                  ) : (
                    'Search'
                  )}
                </button>
              </div>
            </div>
          </form>
          
          {/* Example Queries - Long Form - Subtle/Faded Style */}
          {status === SearchStatus.IDLE && (
            <div className="mt-12 max-w-4xl mx-auto">
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-widest mb-4 text-center opacity-70">
                You can also try the following example queries:
              </p>
              <div className="flex flex-col gap-2">
                {exampleQueries.map((q, idx) => (
                  <button 
                    key={idx}
                    onClick={() => handleSearch(undefined, q)}
                    className="text-left px-4 py-3 rounded-lg text-slate-500 hover:text-slate-900 border border-transparent hover:bg-white hover:border-slate-200 hover:shadow-sm transition-all duration-200 group flex items-start gap-3"
                  >
                    <span className="mt-1 text-slate-300 group-hover:text-amber-500 transition-colors shrink-0">
                      <SearchIcon className="w-4 h-4" />
                    </span>
                    <span className="text-sm leading-relaxed">{q}</span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Loading State */}
        {status === SearchStatus.LOADING && (
          <div className="flex flex-col items-center justify-center py-20 animate-fade-in max-w-2xl mx-auto">
             {/* Drilling Animation */}
             <div className="relative w-20 h-32 mb-8">
                <div className="absolute top-0 left-1/2 -translate-x-1/2 w-10 h-10 border-b-4 border-slate-900"></div> {/* Derrick top */}
                <div className="absolute top-10 left-1/2 -translate-x-1/2 h-20 w-1.5 bg-gradient-to-b from-amber-400 to-amber-600 animate-pulse"></div> {/* Drill string */}
                <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-6 h-6 bg-slate-800 rounded-sm animate-spin">
                  <div className="w-full h-full bg-amber-500 rounded-full scale-50"></div>
                </div> {/* Bit */}
             </div>
            <h3 className="text-xl font-bold text-slate-800 mb-2">Drilling for Data</h3>
            <p className="text-slate-500 font-medium mb-6">{loadingStep}</p>
            
            {/* Progress Bar */}
            <div className="w-full max-w-md space-y-2">
              <div className="flex items-center justify-between text-sm mb-2">
                <span className="text-slate-600 font-medium">加载进度</span>
                <span className="text-amber-600 font-bold">{loadingProgress}%</span>
              </div>
              <div className="w-full h-3 bg-slate-200 rounded-full overflow-hidden shadow-inner relative">
                <div 
                  className="h-full bg-gradient-to-r from-amber-400 via-amber-500 to-amber-600 rounded-full transition-all duration-300 ease-out shadow-sm relative overflow-hidden"
                  style={{ width: `${loadingProgress}%` }}
                >
                  {/* 闪烁动画效果 */}
                  <div 
                    className="absolute inset-0 bg-gradient-to-r from-transparent via-white/30 to-transparent"
                    style={{
                      animation: 'shimmer 2s infinite',
                    }}
                  ></div>
                </div>
              </div>
              <div className="flex items-center justify-center gap-2 text-xs text-slate-400 mt-3">
                <svg className="w-3 h-3 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                <span>Analyzing semantic vectors in subsurface literature...</span>
              </div>
            </div>
            
            {/* 添加闪烁动画样式 */}
            <style>{`
              @keyframes shimmer {
                0% {
                  transform: translateX(-100%);
                }
                100% {
                  transform: translateX(100%);
                }
              }
            `}</style>
          </div>
        )}

        {/* Error State */}
        {status === SearchStatus.ERROR && (
          <div className="bg-red-50 border border-red-200 rounded-xl p-8 text-center max-w-2xl mx-auto mt-12">
            <div className="w-12 h-12 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-2xl">⚠️</span>
            </div>
            <h3 className="text-lg font-bold text-red-800 mb-2">Search Halted</h3>
            <p className="text-red-600 mb-6">{error}</p>
            <button 
              onClick={() => handleSearch()}
              className="px-6 py-2 bg-white border border-red-300 rounded-lg text-red-700 hover:bg-red-50 font-medium transition-colors"
            >
              Retry Operation
            </button>
          </div>
        )}

        {/* Results View */}
        {status === SearchStatus.SUCCESS && results && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 animate-fade-in">
            
            {/* Sidebar Filters & Analytics */}
            <div className="lg:col-span-4 xl:col-span-3 space-y-6">
              
              {/* Filters Section */}
              <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-200">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider px-1">
                    Filters
                  </h3>
                  <button
                    onClick={handleResetFilters}
                    className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold text-amber-600 bg-amber-50 hover:bg-amber-100 border border-amber-200 rounded-lg transition-colors shadow-sm hover:shadow"
                    title="Reset all filters"
                  >
                    <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                    </svg>
                    Reset
                  </button>
                </div>
                
                {/* Year Range Filter */}
                <div className="mb-6">
                  <label className="block text-sm font-medium text-slate-700 mb-3">
                    Year Range
                  </label>
                  <div className="space-y-3">
                    <div className="flex items-center gap-3">
                      <input
                        type="number"
                        value={yearRange[0]}
                        onChange={(e) => {
                          const value = parseInt(e.target.value) || availableYearRange[0];
                          setYearRange([Math.max(availableYearRange[0], Math.min(value, yearRange[1])), yearRange[1]]);
                        }}
                        onFocus={(e) => e.target.select()}
                        min={availableYearRange[0]}
                        max={yearRange[1]}
                        className="w-20 px-2 py-1.5 text-sm border border-slate-300 rounded-lg focus:ring-2 focus:ring-amber-500 focus:border-amber-500"
                      />
                      <span className="text-sm text-slate-500">to</span>
                      <input
                        type="number"
                        value={yearRange[1]}
                        onChange={(e) => {
                          const value = parseInt(e.target.value) || availableYearRange[1];
                          setYearRange([yearRange[0], Math.min(availableYearRange[1], Math.max(value, yearRange[0]))]);
                        }}
                        onFocus={(e) => e.target.select()}
                        min={yearRange[0]}
                        max={availableYearRange[1]}
                        className="w-20 px-2 py-1.5 text-sm border border-slate-300 rounded-lg focus:ring-2 focus:ring-amber-500 focus:border-amber-500"
                      />
                    </div>
                    {/* Dual Range Slider */}
                    <div className="relative py-4">
                      <div className="relative h-2 bg-slate-200 rounded-lg">
                        {/* Active range track */}
                        <div 
                          className="absolute h-2 bg-amber-500 rounded-lg"
                          style={{
                            left: `${((yearRange[0] - availableYearRange[0]) / (availableYearRange[1] - availableYearRange[0])) * 100}%`,
                            width: `${((yearRange[1] - yearRange[0]) / (availableYearRange[1] - availableYearRange[0])) * 100}%`
                          }}
                        />
                        {/* From Year Slider */}
                        <input
                          type="range"
                          min={availableYearRange[0]}
                          max={availableYearRange[1]}
                          value={yearRange[0]}
                          onChange={(e) => {
                            const value = parseInt(e.target.value);
                            setYearRange([Math.min(value, yearRange[1]), yearRange[1]]);
                          }}
                          className="absolute top-0 w-full h-2 bg-transparent appearance-none cursor-pointer"
                          style={{ zIndex: 10 }}
                        />
                        {/* To Year Slider */}
                        <input
                          type="range"
                          min={availableYearRange[0]}
                          max={availableYearRange[1]}
                          value={yearRange[1]}
                          onChange={(e) => {
                            const value = parseInt(e.target.value);
                            setYearRange([yearRange[0], Math.max(value, yearRange[0])]);
                          }}
                          className="absolute top-0 w-full h-2 bg-transparent appearance-none cursor-pointer"
                          style={{ zIndex: 20 }}
                        />
                      </div>
                      {/* Slider thumbs styling */}
                      <style>{`
                        input[type="range"]::-webkit-slider-thumb {
                          appearance: none;
                          width: 18px;
                          height: 18px;
                          border-radius: 50%;
                          background: #f59e0b;
                          border: 2px solid #ffffff;
                          box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
                          cursor: pointer;
                          transition: transform 0.1s ease;
                        }
                        input[type="range"]::-webkit-slider-thumb:hover {
                          transform: scale(1.1);
                        }
                        input[type="range"]::-moz-range-thumb {
                          width: 18px;
                          height: 18px;
                          border-radius: 50%;
                          background: #f59e0b;
                          border: 2px solid #ffffff;
                          box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
                          cursor: pointer;
                          transition: transform 0.1s ease;
                        }
                        input[type="range"]::-moz-range-thumb:hover {
                          transform: scale(1.1);
                        }
                        input[type="range"]::-webkit-slider-runnable-track {
                          background: transparent;
                          height: 2px;
                        }
                        input[type="range"]::-moz-range-track {
                          background: transparent;
                          height: 2px;
                        }
                      `}</style>
                    </div>
                    <div className="flex justify-between text-xs text-slate-500">
                      <span>{availableYearRange[0]}</span>
                      <span className="font-medium text-slate-700">{yearRange[0]} - {yearRange[1]}</span>
                      <span>{availableYearRange[1]}</span>
                    </div>
                  </div>
                </div>

                {/* Citations Filter */}
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-3">
                    Minimum Citations
                  </label>
                  <div className="flex items-center gap-3">
                    <input
                      type="number"
                      value={minCitations}
                      onChange={(e) => {
                        const value = parseInt(e.target.value) || 0;
                        setMinCitations(Math.max(0, value));
                      }}
                      onFocus={(e) => e.target.select()}
                      min={0}
                      placeholder="e.g., 10"
                      className="flex-1 px-3 py-1.5 text-sm border border-slate-300 rounded-lg focus:ring-2 focus:ring-amber-500 focus:border-amber-500"
                    />
                    <span className="text-sm text-slate-500 whitespace-nowrap">
                      {minCitations > 0 ? `≥ ${minCitations}` : 'Any'}
                    </span>
                  </div>
                  <p className="mt-2 text-xs text-slate-400">
                    Filter papers with at least {minCitations || 'any'} citations
                  </p>
                </div>

                {/* Filter Summary */}
                <div className="mt-4 pt-4 border-t border-slate-200">
                  <div className="text-xs text-slate-500">
                    <span className="font-medium text-slate-700">{filteredPapers.length}</span> of{' '}
                    <span className="font-medium text-slate-700">{results.papers.length}</span> papers shown
                  </div>
                </div>
              </div>
              
              {/* Standard Analytics - 延迟渲染，让论文列表先显示 */}
              <div className="pt-2">
                 <h3 className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-3 px-1">
                  Topic Trends
                  {!isStatsReady && (
                    <span className="ml-2 inline-flex items-center">
                      <span className="animate-spin h-3 w-3 border-2 border-amber-500 border-t-transparent rounded-full"></span>
                    </span>
                  )}
                </h3>
                {!isStatsReady ? (
                  <AnalyticsSkeleton />
                ) : (
                  <Analytics stats={results.stats} />
                )}
              </div>
              
              {/* Keyword Cloud - 延迟渲染 */}
              <div className="pt-4">
                {!isStatsReady ? (
                  <KeywordCloudSkeleton />
                ) : (
                  results.stats?.keywordDistribution && results.stats.keywordDistribution.length > 0 && (
                    <SpiralWordCloud keywords={results.stats.keywordDistribution} maxKeywords={30} />
                  )
                )}
              </div>
            </div>

            {/* Main Results List */}
            <div className="lg:col-span-8 xl:col-span-9 space-y-6">
              <div className="flex flex-col gap-4">
                {/* Translation Display */}
                {results.queryInfo?.isTranslated && (
                  <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                    <div className="flex items-start gap-3">
                      <div className="flex-shrink-0 mt-0.5">
                        <span className="text-blue-600 text-sm font-semibold">🌐</span>
                      </div>
                      <div className="flex-1 space-y-2">
                        <div className="text-xs font-semibold text-blue-700 uppercase tracking-wide">
                          Translated Query
                        </div>
                        {isEditingTranslation ? (
                          <div className="space-y-2">
                            <div className="text-xs text-blue-600 mb-1">
                              Original: <span className="font-medium">{results.queryInfo.originalQuery}</span>
                            </div>
                            <div className="flex gap-2">
                              <input
                                type="text"
                                value={translatedQuery}
                                onChange={(e) => setTranslatedQuery(e.target.value)}
                                className="flex-1 px-3 py-2 text-sm border border-blue-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                placeholder="Edit translated query..."
                                autoFocus
                              />
                              <button
                                onClick={() => {
                                  if (translatedQuery.trim()) {
                                    handleSearch(undefined, undefined, true);
                                  }
                                }}
                                className="px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
                              >
                                Search
                              </button>
                              <button
                                onClick={() => {
                                  setIsEditingTranslation(false);
                                  setTranslatedQuery(results.queryInfo?.translatedQuery || '');
                                }}
                                className="px-4 py-2 bg-slate-200 text-slate-700 text-sm font-medium rounded-lg hover:bg-slate-300 transition-colors"
                              >
                                Cancel
                              </button>
                            </div>
                          </div>
                        ) : (
                          <div className="space-y-1">
                            <div className="text-xs text-blue-600 mb-1">
                              Original: <span className="font-medium">{results.queryInfo.originalQuery}</span>
                            </div>
                            <div className="flex items-center gap-2">
                              <span className="text-sm text-blue-900 font-medium">{translatedQuery || results.queryInfo.translatedQuery}</span>
                              <button
                                onClick={() => setIsEditingTranslation(true)}
                                className="text-xs text-blue-600 hover:text-blue-800 underline"
                              >
                                Edit
                              </button>
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                )}

                {/* Generated Answer */}
                {(answer || isGeneratingAnswer || answerError || (results && results.papers && results.papers.length > 0)) && (
                  <div className="bg-gradient-to-br from-indigo-50 to-purple-50 border border-indigo-200 rounded-xl p-5 shadow-sm">
                    <div className="flex items-start gap-3">
                      <div className="flex-shrink-0 mt-0.5">
                        <svg className="w-5 h-5 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                        </svg>
                      </div>
                      <div className="flex-1 space-y-2">
                        <div className="text-xs font-semibold text-indigo-700 tracking-wide">
                          Summary of Search Papers
                          {papersUsed > 0 && (
                            <span className="ml-2 text-indigo-600 font-normal">
                              (Based on {papersUsed} matched paper{papersUsed !== 1 ? 's' : ''})
                            </span>
                          )}
                        </div>
                        {isGeneratingAnswer ? (
                          <div className="flex items-center gap-2 text-sm text-indigo-600">
                            <span className="animate-spin h-4 w-4 border-2 border-indigo-500 border-t-transparent rounded-full"></span>
                            <span>Generating answer based on retrieved papers...</span>
                          </div>
                        ) : answerError ? (
                          <div className="space-y-2">
                            <div className="text-sm text-red-600">
                              {answerError}
                            </div>
                            <button
                              onClick={() => {
                                const searchQuery = currentSearchQueryRef.current;
                                const papers = currentPapersRef.current;
                                if (searchQuery && papers.length > 0) {
                                  generateAnswerForQuery(searchQuery, papers);
                                }
                              }}
                              className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm font-medium"
                            >
                              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                              </svg>
                              <span>Retry</span>
                            </button>
                          </div>
                        ) : answer ? (
                          <div className="space-y-3">
                            <div className={`relative ${!isAnswerExpanded ? 'max-h-32 overflow-hidden' : ''}`}>
                              <div className="text-sm text-indigo-900 leading-relaxed prose prose-sm prose-indigo max-w-none">
                                <ReactMarkdown
                                  components={{
                                    p: ({node, ...props}) => <p className="mb-3 last:mb-0" {...props} />,
                                    h1: ({node, ...props}) => <h1 className="text-lg font-bold mb-3 mt-4 first:mt-0 text-indigo-900" {...props} />,
                                    h2: ({node, ...props}) => <h2 className="text-base font-bold mb-2 mt-4 first:mt-0 text-indigo-900" {...props} />,
                                    h3: ({node, ...props}) => <h3 className="text-sm font-bold mb-2 mt-3 first:mt-0 text-indigo-900" {...props} />,
                                    ul: ({node, ...props}) => <ul className="list-disc list-inside mb-3 space-y-1 ml-2" {...props} />,
                                    ol: ({node, ...props}) => <ol className="list-decimal list-inside mb-3 space-y-1 ml-2" {...props} />,
                                    li: ({node, ...props}) => <li className="ml-2" {...props} />,
                                    code: ({node, inline, ...props}: any) => 
                                      inline ? (
                                        <code className="bg-indigo-100 px-1.5 py-0.5 rounded text-xs font-mono text-indigo-800" {...props} />
                                      ) : (
                                        <code className="bg-indigo-100 px-2 py-1 rounded text-xs font-mono text-indigo-800 block mb-2 overflow-x-auto" {...props} />
                                      ),
                                    pre: ({node, ...props}) => <pre className="bg-indigo-100 p-3 rounded overflow-x-auto text-xs mb-3" {...props} />,
                                    blockquote: ({node, ...props}) => <blockquote className="border-l-4 border-indigo-300 pl-3 italic my-3 text-indigo-700" {...props} />,
                                    strong: ({node, ...props}) => <strong className="font-semibold text-indigo-900" {...props} />,
                                    em: ({node, ...props}) => <em className="italic" {...props} />,
                                    a: ({node, ...props}) => <a className="text-indigo-600 hover:text-indigo-800 underline" target="_blank" rel="noopener noreferrer" {...props} />,
                                    hr: ({node, ...props}) => <hr className="my-4 border-indigo-200" {...props} />,
                                  }}
                                >
                                  {answer}
                                </ReactMarkdown>
                              </div>
                              {!isAnswerExpanded && (
                                <div className="absolute bottom-0 left-0 right-0 h-10 bg-gradient-to-t from-indigo-50 to-transparent pointer-events-none"></div>
                              )}
                            </div>
                            <button
                              onClick={() => setIsAnswerExpanded(!isAnswerExpanded)}
                              className="flex items-center gap-1.5 text-sm font-medium text-indigo-600 hover:text-indigo-800 transition-colors"
                            >
                              {isAnswerExpanded ? (
                                <>
                                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
                                  </svg>
                                  <span>Show less</span>
                                </>
                              ) : (
                                <>
                                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                                  </svg>
                                  <span>Show more</span>
                                </>
                              )}
                            </button>
                          </div>
                        ) : (
                          <div className="space-y-3">
                            <p className="text-sm text-indigo-700">
                              Click the button below to generate an AI-powered summary based on the retrieved papers.
                            </p>
                            <button
                              onClick={() => {
                                const searchQuery = currentSearchQueryRef.current;
                                const papers = currentPapersRef.current;
                                if (searchQuery && papers.length > 0) {
                                  generateAnswerForQuery(searchQuery, papers);
                                }
                              }}
                              disabled={isGeneratingAnswer || currentPapersRef.current.length === 0}
                              className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed"
                            >
                              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                              </svg>
                              <span>Generate AI Summary</span>
                            </button>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                )}

                {/* Results Header */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between bg-white p-4 rounded-xl border border-slate-200 shadow-sm gap-4">
                  <div>
                    <h2 className="text-lg font-bold text-slate-800">
                      Results Breakdown
                    </h2>
                    {(() => {
                      const totalFiltered = filteredPapers.length;
                      const totalResults = results.papers.length;
                      const highlyRelated = filteredPapers.filter(p => p.relevanceScore >= 10).length;
                      const related = filteredPapers.filter(p => p.relevanceScore < 10).length;
                      
                      if (totalFiltered === 0) {
                        return (
                          <p className="text-sm text-slate-500">
                            No documents match the current filters
                          </p>
                        );
                      }
                      
                      if (highlyRelated > 0 && related > 0) {
                        return (
                          <p className="text-sm text-slate-500">
                            Showing <span className="font-semibold text-slate-700">{highlyRelated}</span> highly related and <span className="font-semibold text-slate-700">{related}</span> related documents
                            {totalFiltered < totalResults && (
                              <span className="text-slate-400"> (filtered from {totalResults})</span>
                            )}
                          </p>
                        );
                      } else if (highlyRelated > 0) {
                        return (
                          <p className="text-sm text-slate-500">
                            Showing <span className="font-semibold text-slate-700">{highlyRelated}</span> highly related {highlyRelated === 1 ? 'document' : 'documents'}
                            {totalFiltered < totalResults && (
                              <span className="text-slate-400"> (filtered from {totalResults})</span>
                            )}
                          </p>
                        );
                      } else if (related > 0) {
                        return (
                          <p className="text-sm text-slate-500">
                            Showing <span className="font-semibold text-slate-700">{related}</span> related {related === 1 ? 'document' : 'documents'}
                            {totalFiltered < totalResults && (
                              <span className="text-slate-400"> (filtered from {totalResults})</span>
                            )}
                          </p>
                        );
                      } else {
                        return (
                          <p className="text-sm text-slate-500">
                            No documents found
                          </p>
                        );
                      }
                    })()}
                  </div>
                  
                  <div className="flex items-center gap-3">
                    {/* 导出按钮 */}
                    <div className="relative" ref={exportMenuRef}>
                      <button
                        onClick={() => setShowExportMenu(!showExportMenu)}
                        disabled={filteredPapers.length === 0}
                        className={`flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-lg border transition-colors ${
                          filteredPapers.length === 0
                            ? 'border-slate-200 text-slate-300 cursor-not-allowed bg-slate-50'
                            : 'border-slate-300 text-slate-700 bg-white hover:bg-slate-50 hover:border-slate-400'
                        }`}
                        title="导出论文数据"
                      >
                        <DownloadIcon className="w-4 h-4" />
                        <span>导出</span>
                        <svg 
                          className={`w-3 h-3 transition-transform ${showExportMenu ? 'rotate-180' : ''}`}
                          fill="none" 
                          stroke="currentColor" 
                          viewBox="0 0 24 24"
                        >
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                        </svg>
                      </button>
                      
                      {/* 导出菜单下拉框 */}
                      {showExportMenu && filteredPapers.length > 0 && (
                        <div className="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-slate-200 py-1 z-50">
                          <button
                            onClick={() => handleExport('csv')}
                            className="w-full text-left px-4 py-2 text-sm text-slate-700 hover:bg-slate-50 flex items-center gap-2"
                          >
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                            </svg>
                            <span>导出为 CSV</span>
                          </button>
                          <button
                            onClick={() => handleExport('json')}
                            className="w-full text-left px-4 py-2 text-sm text-slate-700 hover:bg-slate-50 flex items-center gap-2"
                          >
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
                            </svg>
                            <span>导出为 JSON</span>
                          </button>
                          <div className="border-t border-slate-200 my-1"></div>
                          <div className="px-4 py-2 text-xs text-slate-500">
                            将导出 {filteredPapers.length} 篇论文
                          </div>
                        </div>
                      )}
                    </div>

                    {/* 排序选择器 */}
                    <div className="flex items-center gap-2 text-sm text-slate-500 bg-slate-50 px-3 py-1.5 rounded-lg border border-slate-100">
                      <span className="font-medium text-slate-700">Sort:</span>
                      <select 
                        value={sortBy === 'relevance' ? 'Semantic Relevance' : sortBy === 'year' ? 'Year (Newest)' : 'Citations'}
                        onChange={handleSortChange}
                        className="border-none bg-transparent font-medium text-slate-900 focus:ring-0 cursor-pointer text-sm p-0 pr-6"
                      >
                        <option value="Semantic Relevance">Semantic Relevance</option>
                        <option value="Year (Newest)">Year (Newest)</option>
                        <option value="Citations">Citations</option>
                      </select>
                    </div>
                  </div>
                </div>
              </div>

              <div className="space-y-4">
                {filteredPapers.length > 0 ? (
                  filteredPapers.map((paper) => (
                    <PaperCard key={paper.id} paper={paper} searchQuery={query} />
                  ))
                ) : (
                  <div className="bg-white rounded-xl p-8 text-center border border-slate-200">
                    <div className="w-12 h-12 bg-slate-100 rounded-full flex items-center justify-center mx-auto mb-4">
                      <span className="text-2xl">🔍</span>
                    </div>
                    <h3 className="text-lg font-bold text-slate-800 mb-2">No Results Match Filters</h3>
                    <p className="text-slate-500 mb-4">
                      Try adjusting the year range or citation threshold
                    </p>
                    <button
                      onClick={handleResetFilters}
                      className="px-4 py-2 bg-slate-900 text-white text-sm font-medium rounded-lg hover:bg-slate-800 transition-colors"
                    >
                      Reset Filters
                    </button>
                  </div>
                )}
              </div>

              {/* Pagination - 真正的分页控件 */}
              {pagination && pagination.totalPages > 1 && (
                <div className="flex flex-col items-center gap-4 mt-12 pb-12">
                  {/* 分页信息 */}
                  <div className="text-sm text-slate-500">
                    显示第 <span className="font-semibold text-slate-700">{(currentPage - 1) * PAGE_SIZE + 1}</span> - <span className="font-semibold text-slate-700">{Math.min(currentPage * PAGE_SIZE, pagination.totalItems)}</span> 条，共 <span className="font-semibold text-slate-700">{pagination.totalItems}</span> 条结果
                  </div>
                  
                  <nav className="flex items-center gap-2">
                    {/* Previous 按钮 */}
                    <button 
                      onClick={() => handlePageChange(currentPage - 1)}
                      disabled={currentPage === 1 || status === SearchStatus.LOADING}
                      className={`px-4 py-2 border rounded-lg text-sm font-medium transition-colors ${
                        currentPage === 1 || status === SearchStatus.LOADING
                          ? 'border-slate-100 text-slate-300 cursor-not-allowed'
                          : 'border-slate-200 text-slate-600 hover:bg-slate-50 hover:border-slate-300'
                      }`}
                    >
                      Previous
                    </button>
                    
                    {/* 页码按钮 */}
                    <div className="flex gap-1">
                      {(() => {
                        const totalPages = pagination.totalPages;
                        const pages: (number | string)[] = [];
                        
                        // 计算要显示的页码
                        if (totalPages <= 7) {
                          // 总页数小于等于7，显示所有页码
                          for (let i = 1; i <= totalPages; i++) {
                            pages.push(i);
                          }
                        } else {
                          // 总页数大于7，显示部分页码
                          if (currentPage <= 4) {
                            // 当前页靠近开头
                            pages.push(1, 2, 3, 4, 5, '...', totalPages);
                          } else if (currentPage >= totalPages - 3) {
                            // 当前页靠近结尾
                            pages.push(1, '...', totalPages - 4, totalPages - 3, totalPages - 2, totalPages - 1, totalPages);
                          } else {
                            // 当前页在中间
                            pages.push(1, '...', currentPage - 1, currentPage, currentPage + 1, '...', totalPages);
                          }
                        }
                        
                        return pages.map((page, idx) => {
                          if (page === '...') {
                            return (
                              <span 
                                key={`ellipsis-${idx}`} 
                                className="w-9 h-9 flex items-center justify-center text-slate-400"
                              >
                                ...
                              </span>
                            );
                          }
                          
                          const pageNum = page as number;
                          const isActive = pageNum === currentPage;
                          
                          return (
                            <button 
                              key={pageNum}
                              onClick={() => handlePageChange(pageNum)}
                              disabled={status === SearchStatus.LOADING}
                              className={`w-9 h-9 flex items-center justify-center rounded-lg text-sm font-bold transition-colors ${
                                isActive
                                  ? 'bg-amber-500 text-white shadow-md cursor-default' 
                                  : status === SearchStatus.LOADING
                                    ? 'text-slate-300 cursor-not-allowed'
                                    : 'text-slate-600 hover:bg-slate-100'
                              }`}
                            >
                              {pageNum}
                            </button>
                          );
                        });
                      })()}
                    </div>
                    
                    {/* Next 按钮 */}
                    <button 
                      onClick={() => handlePageChange(currentPage + 1)}
                      disabled={currentPage === pagination.totalPages || status === SearchStatus.LOADING}
                      className={`px-4 py-2 border rounded-lg text-sm font-medium transition-colors flex items-center gap-1 ${
                        currentPage === pagination.totalPages || status === SearchStatus.LOADING
                          ? 'border-slate-100 text-slate-300 cursor-not-allowed'
                          : 'border-slate-200 text-slate-600 hover:bg-slate-50 hover:border-slate-300'
                      }`}
                    >
                      Next <ChevronRight className="w-3 h-3" />
                    </button>
                  </nav>
                  
                  {/* 快速跳转 */}
                  <div className="flex items-center gap-2 text-sm text-slate-500">
                    <span>跳转到</span>
                    <input
                      type="number"
                      min={1}
                      max={pagination.totalPages}
                      value={currentPage}
                      onChange={(e) => {
                        const value = parseInt(e.target.value);
                        if (value >= 1 && value <= pagination.totalPages) {
                          handlePageChange(value);
                        }
                      }}
                      className="w-16 px-2 py-1 border border-slate-300 rounded-lg text-center focus:ring-2 focus:ring-amber-500 focus:border-amber-500"
                    />
                    <span>页</span>
                  </div>
                </div>
              )}
            </div>

          </div>
        )}
      </main>
    </div>
  );
}

export default App;