import { Paper } from '../types';

/**
 * 导出论文数据为CSV格式
 * @param papers 论文列表
 * @param filename 文件名（不含扩展名）
 */
export function exportToCSV(papers: Paper[], filename: string = 'papers'): void {
  if (papers.length === 0) {
    alert('没有可导出的论文数据');
    return;
  }

  // CSV表头（只包含标题、作者、年份、期刊）
  const headers = [
    'Title',
    'Authors',
    'Year',
    'Journal'
  ];

  // 构建CSV内容
  const rows = papers.map(paper => {
    // 处理可能包含逗号、引号或换行符的字段
    const escapeCSV = (value: any): string => {
      if (value === null || value === undefined) return '';
      const str = String(value);
      // 如果包含逗号、引号或换行符，需要用引号包裹，并转义内部引号
      if (str.includes(',') || str.includes('"') || str.includes('\n')) {
        return `"${str.replace(/"/g, '""')}"`;
      }
      return str;
    };

    return [
      escapeCSV(paper.title),
      escapeCSV(paper.authors?.join('; ') || ''),
      escapeCSV(paper.year || ''),
      escapeCSV(paper.journal || '')
    ].join(',');
  });

  // 组合表头和数据
  const csvContent = [headers.join(','), ...rows].join('\n');

  // 添加BOM以支持中文
  const BOM = '\uFEFF';
  const blob = new Blob([BOM + csvContent], { type: 'text/csv;charset=utf-8;' });

  // 创建下载链接
  const link = document.createElement('a');
  const url = URL.createObjectURL(blob);
  link.setAttribute('href', url);
  link.setAttribute('download', `${filename}_${new Date().toISOString().split('T')[0]}.csv`);
  link.style.visibility = 'hidden';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

/**
 * 导出论文数据为JSON格式
 * @param papers 论文列表
 * @param filename 文件名（不含扩展名）
 * @param includeMetadata 是否包含元数据（查询信息、统计信息等）
 * @param metadata 可选的元数据对象
 */
export function exportToJSON(
  papers: Paper[],
  filename: string = 'papers',
  includeMetadata: boolean = false,
  metadata?: {
    query?: string;
    totalPapers?: number;
    exportDate?: string;
    [key: string]: any;
  }
): void {
  if (papers.length === 0) {
    alert('没有可导出的论文数据');
    return;
  }

  // 只保留标题、作者、年份、期刊四个字段
  const simplifiedPapers = papers.map(paper => ({
    title: paper.title,
    authors: paper.authors || [],
    year: paper.year || null,
    journal: paper.journal || ''
  }));

  const exportData: any = {
    papers: simplifiedPapers,
    exportInfo: {
      exportDate: new Date().toISOString(),
      totalPapers: papers.length
    }
  };

  // 如果包含元数据，添加到导出数据中
  if (includeMetadata && metadata) {
    exportData.metadata = {
      ...metadata,
      exportDate: new Date().toISOString()
    };
  }

  // 转换为JSON字符串（格式化）
  const jsonContent = JSON.stringify(exportData, null, 2);

  // 创建下载链接
  const blob = new Blob([jsonContent], { type: 'application/json;charset=utf-8' });
  const link = document.createElement('a');
  const url = URL.createObjectURL(blob);
  link.setAttribute('href', url);
  link.setAttribute('download', `${filename}_${new Date().toISOString().split('T')[0]}.json`);
  link.style.visibility = 'hidden';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

/**
 * 导出论文数据为Excel格式（使用CSV格式，Excel可以打开）
 * @param papers 论文列表
 * @param filename 文件名（不含扩展名）
 */
export function exportToExcel(papers: Paper[], filename: string = 'papers'): void {
  // Excel可以打开CSV文件，所以直接使用CSV导出
  exportToCSV(papers, filename);
}

