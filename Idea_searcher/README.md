# Idea-Searcher

面向 **油气（Oil & Gas）** 领域的学术文献语义检索系统，支持自然语言查询与智能排序。

## 核心功能

- **混合语义检索**：结合 Elasticsearch 关键词检索、Milvus 向量检索和 Reranker 重排序，提升检索相关性
- **中英翻译**：中文查询自动翻译为英文后检索
- **AI 摘要**：基于检索结果，调用大模型生成领域相关的简要回答
- **相似论文**：根据单篇论文查找相关文献
- **筛选与导出**：支持按年份、引用数筛选，按相关性/年份/引用排序，支持 CSV/JSON 导出
- **用户反馈**：对检索结果进行相关度标注，用于后续优化

## 技术架构

| 层级 | 技术 |
|------|------|
| 前端 | React + Vite + TypeScript |
| 后端 | Python 3 + FastAPI |
| 检索 | Elasticsearch + Milvus（向量库）|
| 模型 | Embedding（qwen3-embedding:4b）、Reranker（OpenScholar_Reranker）|
| 缓存 | 内存 / SQLite / Redis（可选）|

## 快速启动

1. 复制 `.env.example` 为 `.env`，配置 ES、Milvus 连接及 API 密钥
2. 启动后端：`python backend.py`（默认端口 5000）
3. 启动前端：`npm install && npm run dev`

详细模块说明见 [modules.md](./modules.md)。
