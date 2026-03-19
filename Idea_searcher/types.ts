export interface Paper {
  id: string;
  title: string;
  authors: string[];
  year: number;
  journal: string;
  abstract: string;
  relevanceScore: number; // 0 to 100
  semanticInsight: string; // Why this paper matches the query specifically
  type: 'Journal' | 'Conference' | 'Thesis' | 'Report';
  doi?: string;
  citationCount: number;
  keywords?: string[]; // 论文关键词
}

// 关键词分布
export interface KeywordDistribution {
  keyword: string;
  count: number;
}

export interface SearchStats {
  totalPapers: number;
  yearDistribution: { year: number; count: number }[];
  keywordDistribution?: KeywordDistribution[]; // 关键词分布统计
  topicMaturity?: number; // 0 (Concept) to 100 (Standard Practice)
}

export interface QueryInfo {
  originalQuery: string;
  translatedQuery: string;
  isTranslated: boolean;
}

// 分页信息
export interface PaginationInfo {
  page: number;        // 当前页码
  pageSize: number;    // 每页数量
  totalItems: number;  // 总结果数
  totalPages: number;  // 总页数
}

// 搜索结果
export interface SearchResult {
  papers: Paper[];
  stats: SearchStats;
  queryInfo?: QueryInfo;
  pagination?: PaginationInfo;
}

export enum SearchStatus {
  IDLE,
  LOADING,
  SUCCESS,
  ERROR
}

// 相似论文（带相似度分数）
export interface SimilarPaper extends Omit<Paper, 'relevanceScore' | 'semanticInsight' | 'type'> {
  similarityScore: number; // 相似度分数 0-100
  distance?: number; // 向量距离（可选）
}

// 相似论文推荐结果
export interface SimilarPapersResult {
  papers: SimilarPaper[];
  sourcePaper?: {
    id: string;
    title: string;
    abstract?: string;
    authors?: string[];
    year?: number;
    journal?: string;
  };
}