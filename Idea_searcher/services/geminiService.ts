import { SearchResult, SimilarPapersResult, Paper } from "../types";

// [Configuration]
// 这是您的 Python FastAPI 后端地址。
// 可以通过环境变量 VITE_API_BASE_URL 配置，默认使用 localhost
// 生产环境：在 .env 文件中设置 VITE_API_BASE_URL=http://your-server-ip:5000
// 
// 注意：Vite 的环境变量必须以 VITE_ 开头才能在前端代码中访问
const API_BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || "http://127.0.0.1:5000";
const API_URL = `${API_BASE_URL}/search`;
const SIMILAR_API_URL = `${API_BASE_URL}/similar`;
const GENERATE_ANSWER_API_URL = `${API_BASE_URL}/generate_answer`;
const FEEDBACK_API_URL = `${API_BASE_URL}/feedback`; 

// 搜索参数接口
export interface SearchParams {
  query: string;
  page?: number;      // 当前页码（从1开始，默认1）
  pageSize?: number;  // 每页数量（默认10）
  topK?: number;      // 总召回数量（默认50）
}

export const searchPapers = async (params: SearchParams | string): Promise<SearchResult> => {
  try {
    // 兼容旧的字符串参数调用方式
    const searchParams: SearchParams = typeof params === 'string' 
      ? { query: params } 
      : params;
    
    const { query, page = 1, pageSize = 10, topK = 50 } = searchParams;
    
    console.log(`Sending search query to ${API_URL}:`, { query, page, pageSize, topK });

    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        query: query,
        page: page,
        page_size: pageSize,
        top_k: topK
      }),
    });

    if (!response.ok) {
      throw new Error(`Backend API Error: ${response.status} ${response.statusText}`);
    }

    const data = await response.json();
    
    // 返回包含分页信息的完整结果
    return data as SearchResult;

  } catch (error) {
    console.error("Search request failed:", error);
    // 这里抛出错误，以便 UI 层显示 "Search Halted" 错误界面
    throw error;
  }
};

// 相似论文推荐参数
export interface SimilarParams {
  paperId: string;
  topK?: number;
}

/**
 * 获取相似论文推荐
 * @param params 相似论文参数
 * @returns 相似论文列表
 */
export const getSimilarPapers = async (params: SimilarParams): Promise<SimilarPapersResult> => {
  try {
    const { paperId, topK = 10 } = params;
    
    console.log(`Fetching similar papers for: ${paperId}`);

    const response = await fetch(SIMILAR_API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        paper_id: paperId,
        top_k: topK
      }),
    });

    if (!response.ok) {
      throw new Error(`Backend API Error: ${response.status} ${response.statusText}`);
    }

    const data = await response.json();
    return data as SimilarPapersResult;

  } catch (error) {
    console.error("Similar papers request failed:", error);
    throw error;
  }
};

// 生成回答参数
export interface GenerateAnswerParams {
  query: string;
  papers: Paper[];
  minScore?: number; // 最低分数阈值，默认70
}

// 生成回答响应
export interface GenerateAnswerResult {
  answer: string;
  papers_used: number;
}

/**
 * 根据检索到的文献生成回答
 * @param params 生成回答参数
 * @returns 生成的回答文本和使用的论文数量
 */
export const generateAnswer = async (params: GenerateAnswerParams): Promise<GenerateAnswerResult> => {
  try {
    const { query, papers, minScore = 70 } = params;
    
    console.log(`Generating answer for query: ${query}, using ${papers.length} papers`);

    const response = await fetch(GENERATE_ANSWER_API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        query: query,
        papers: papers,
        min_score: minScore
      }),
    });

    if (!response.ok) {
      throw new Error(`Backend API Error: ${response.status} ${response.statusText}`);
    }

    const data = await response.json();
    return data as GenerateAnswerResult;

  } catch (error) {
    console.error("Generate answer request failed:", error);
    throw error;
  }
};

// 用户反馈参数
export interface FeedbackParams {
  query: string;  // 查询文本
  paperId: string;  // 论文ID
  label: number;  // 用户反馈：2=高度相关, 1=部分相关, -1=不相关, 0=未判断
}

// 用户反馈响应
export interface FeedbackResult {
  success: boolean;
  message: string;
}

/**
 * 提交用户反馈
 * @param params 反馈参数
 * @returns 反馈结果
 */
export const submitFeedback = async (params: FeedbackParams): Promise<FeedbackResult> => {
  try {
    const { query, paperId, label } = params;
    
    console.log(`Submitting feedback: query=${query.substring(0, 50)}..., paperId=${paperId}, label=${label}`);

    const response = await fetch(FEEDBACK_API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        query: query,
        paper_id: paperId,
        label: label
      }),
    });

    if (!response.ok) {
      throw new Error(`Backend API Error: ${response.status} ${response.statusText}`);
    }

    const data = await response.json();
    return data as FeedbackResult;

  } catch (error) {
    console.error("Feedback request failed:", error);
    throw error;
  }
};