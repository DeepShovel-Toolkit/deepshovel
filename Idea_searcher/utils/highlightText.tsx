import React from 'react';

/**
 * 将查询字符串分解为关键词
 * 去除常见的停用词和标点符号
 */
function extractKeywords(query: string): string[] {
  // 常见英文停用词
  const stopWords = new Set([
    'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
    'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
    'to', 'was', 'will', 'with', 'what', 'when', 'where', 'who', 'how'
  ]);

  // 分词并过滤
  const words = query
    .toLowerCase()
    .replace(/[^\w\s\u4e00-\u9fa5]/g, ' ') // 保留英文、数字和中文字符
    .split(/\s+/)
    .filter(word => word.length > 2 && !stopWords.has(word)); // 至少3个字符且不是停用词

  // 去重
  return Array.from(new Set(words));
}

/**
 * 高亮文本中匹配查询的部分
 * @param text - 要高亮的文本
 * @param query - 用户搜索查询
 * @returns React 元素，包含高亮标记的文本
 */
/**
 * 清理关键词：去除单引号、双引号和其他不需要的字符
 * @param keyword 原始关键词
 * @returns 清理后的关键词
 */
export function cleanKeyword(keyword: string): string {
  if (!keyword) return '';
  
  // 去除首尾空格
  let cleaned = keyword.trim();
  
  // 去除单引号和双引号（包括中文引号）
  cleaned = cleaned.replace(/^['"''""]+|['"''""]+$/g, '');
  
  // 再次去除首尾空格
  cleaned = cleaned.trim();
  
  return cleaned;
}

/**
 * 清理关键词数组
 * @param keywords 关键词数组
 * @returns 清理后的关键词数组
 */
export function cleanKeywords(keywords: string[]): string[] {
  if (!keywords || !Array.isArray(keywords)) return [];
  
  return keywords
    .map(cleanKeyword)
    .filter(kw => kw.length > 0); // 过滤掉空字符串
}

export function highlightText(text: string, query: string): React.ReactNode {
  if (!text || !query) {
    return text;
  }

  const keywords = extractKeywords(query);
  
  if (keywords.length === 0) {
    return text;
  }

  // 创建正则表达式，匹配任何关键词（不区分大小写）
  // 使用单词边界 \b 确保只匹配完整单词，不匹配子字符串
  // 按长度降序排列，确保先匹配较长的关键词
  const sortedKeywords = keywords.sort((a, b) => b.length - a.length);
  const pattern = new RegExp(
    `\\b(${sortedKeywords.map(k => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})\\b`,
    'gi'
  );

  // 分割文本并高亮匹配部分
  const parts = text.split(pattern);
  
  return (
    <>
      {parts.map((part, index) => {
        // 检查该部分是否匹配关键词
        const isMatch = keywords.some(keyword => 
          part.toLowerCase() === keyword.toLowerCase()
        );
        
        if (isMatch) {
          return (
            <span key={index} className="text-red-600 font-semibold">
              {part}
            </span>
          );
        }
        
        return <span key={index}>{part}</span>;
      })}
    </>
  );
}

