# Idea-Searcher 模块说明

本文档介绍拆分后的后端模块、代码结构与文件组织。

---

## 一、文件结构总览

```
Idea-Searcher/
├── backend.py                 # 主入口（约 297 行）
├── modules.md                 # 本文档
│
├── config/                    # 配置层
│   ├── __init__.py
│   ├── constants.py           # 常量与 get_api_key
│   └── settings.py            # Pydantic 配置类
│
├── core/                      # 核心检索层
│   ├── __init__.py
│   ├── milvus_searcher.py     # Milvus 向量检索
│   ├── embedding.py           # 文本向量化服务
│   ├── reranker.py            # Reranker 二次排序服务
│   └── searchers/
│       ├── __init__.py
│       ├── base.py            # 检索器抽象基类
│       ├── es_searcher.py     # ES 检索器
│       └── hybrid_searcher.py # 混合检索编排
│
├── api/                       # API 层
│   ├── __init__.py
│   ├── schemas.py             # Pydantic 请求/响应模型
│   ├── services.py            # 搜索服务（search_api、search_api_async）
│   └── routes.py              # FastAPI 路由定义
│
├── utils/                     # 工具层
│   ├── __init__.py
│   ├── text_utils.py          # 文本清理、token 估算
│   ├── score_utils.py         # 分数归一化
│   ├── retrieval_utils.py     # 动态召回量计算
│   ├── translation_utils.py  # 中英翻译
│   ├── answer_utils.py        # 回答生成
│   └── cache.py               # 缓存（内存/SQLite/Redis）
│
└── scripts/
    ├── __init__.py
    └── run_cli.py             # 命令行入口
```

---

## 二、各模块详解

### 2.1 config/ 配置层

| 文件 | 职责 | 主要内容 |
|------|------|----------|
| **constants.py** | 系统常量与 API 密钥管理 | `DEFAULT_RERANKER_MAX_TOKENS`、`DEFAULT_RERANKER_SAFETY_MARGIN`、`DEFAULT_RERANKER_QUERY_RESERVED`、`DEFAULT_RERANKER_DOC_FALLBACK`、`DEFAULT_RERANKER_SCORE_THRESHOLD`、`DEFAULT_EMBED_DTYPE`；`get_api_key(env_var_name, description, fallback_env_vars)` |
| **settings.py** | Pydantic 配置 | `ESSettings`、`MilvusSettings`、`APISettings`、`RerankerSettings`、`SearchSettings`、`CacheSettings`、`ServerSettings`、`LogSettings`；`get_settings()`、`reload_settings()` |
| **__init__.py** | 统一导出 | 导出 settings 与 constants 中的所有公共对象 |

---

### 2.2 core/ 核心检索层

| 文件 | 类/函数 | 职责 |
|------|---------|------|
| **milvus_searcher.py** | `MilvusSearcher` | Milvus 向量检索：`connect()`、`disconnect()`、`load_collection()`、`search(query_vector, top_k, search_params)`、`get_stats()`；支持 L2、IP、COSINE 等距离度量 |
| **embedding.py** | `EmbeddingService` | 文本向量化：`embed(text, add_prompt)`、`add_query_prompt(query)`；使用 OpenAI 兼容 API；文献检索专用 prompt |
| **reranker.py** | `RerankerService` | Cohere 兼容 API 二次排序：`rerank(query_text, results, top_n)`；文档截断、跳过短文本、处理 rerank 异常 |
| **searchers/base.py** | `BaseSearcher` | 检索器抽象基类，定义 `connect`、`disconnect`、`search`、`search_async` 等接口 |
| **searchers/es_searcher.py** | `ESSearcher` | 独立 ES 检索器（可选使用，混合检索中直接使用 Elasticsearch 客户端） |
| **searchers/hybrid_searcher.py** | `HybridSearcher` | 混合检索编排：`connect_all`、`disconnect_all`；`_search_es`、`_fetch_es_docs_by_ids`；`hybrid_search`、`hybrid_search_async`；`find_similar_papers`、`find_similar_papers_async`；`get_stats`；内部使用 MilvusSearcher、EmbeddingService、RerankerService |

---

### 2.3 api/ API 层

| 文件 | 内容 | 职责 |
|------|------|------|
| **schemas.py** | `SearchRequest`、`SearchResponse`、`PaginationInfo`、`SimilarRequest`、`SimilarResponse`、`GenerateAnswerRequest`、`GenerateAnswerResponse`、`FeedbackRequest`、`FeedbackResponse` | Pydantic 请求/响应模型 |
| **services.py** | `search_api()`、`search_api_async()`；内部：`_results_to_papers`、`_build_keyword_distribution`、`_empty_result` | 搜索业务逻辑：中文翻译、调用 HybridSearcher、结果格式化为 papers 格式、年份/关键词统计、缓存 |
| **routes.py** | `router`（APIRouter） | 路由：`GET /`、`GET /health`、`GET /stats`、`POST /search`、`POST /generate_answer`、`POST /similar`、`POST /feedback` |

---

### 2.4 utils/ 工具层

| 文件 | 函数 | 职责 |
|------|------|------|
| **text_utils.py** | `clean_abstract`、`clean_keyword`、`clean_keywords`、`contains_chinese`、`count_words`、`estimate_token_length`、`truncate_text_for_reranker` | 文本清理（JATS 标签、关键词）、中文字符检测、词数统计、token 估算、Reranker 文档截断 |
| **score_utils.py** | `normalize_scores`、`normalize_distances` | 分数归一化（min_max、z_score）；距离转相似度 |
| **retrieval_utils.py** | `calculate_dynamic_weights`、`calculate_dynamic_retrieval_topk` | 根据查询长度动态计算 ES/Milvus 权重和召回量 |
| **translation_utils.py** | `translate_chinese_to_english` | 中文查询翻译为英文 |
| **answer_utils.py** | `generate_answer_from_papers` | 基于检索论文生成 LLM 回答 |
| **cache.py** | `init_cache`、`get_cache`、`set_cache`、`get_answer_cache`、`set_answer_cache`、`close_cache`、`generate_cache_key` | 搜索与回答缓存；支持内存、SQLite、Redis |

---

### 2.5 backend.py 入口

| 部分 | 内容 |
|------|------|
| 日志 | 配置 `logs/search_hybrid.log` 与 StreamHandler |
| 线程池 | `_thread_pool`（8 workers） |
| 全局检索器 | `_global_searcher`、`get_global_searcher()`、`initialize_searcher()` |
| FastAPI | `app`、CORS、`api_routes.router` 挂载、`_get_searcher`/`_get_thread_pool` 注入 |
| 生命周期 | `startup_event`：初始化检索器、缓存；`shutdown_event`：断开连接、关闭缓存 |
| main() | 命令行模式（`--query_text`）或启动 uvicorn 服务器 |

---

### 2.6 scripts/ 脚本

| 文件 | 职责 |
|------|------|
| **run_cli.py** | 命令行入口，调用 `backend.main()`；可执行 `python -m scripts.run_cli` 或 `python scripts/run_cli.py` |

---

## 三、依赖关系图

```
backend.py
  │
  ├── api.routes.router
  │     ├── api.services.search_api_async ─── utils (clean_abstract, contains_chinese, translate, ...)
  │     ├── utils.generate_answer_from_papers
  │     └── get_searcher() ─────────────────► HybridSearcher
  │
  └── initialize_searcher() ─────────────────► HybridSearcher
        │
        ├── core.milvus_searcher.MilvusSearcher
        │     └── config.constants (DEFAULT_EMBED_DTYPE)
        │
        ├── core.embedding.EmbeddingService
        │     └── config.constants (get_api_key)
        │
        └── core.reranker.RerankerService
              ├── config.constants (DEFAULT_RERANKER_*, get_api_key)
              └── utils.text_utils (truncate_text_for_reranker)
```

---

## 四、API 端点对照

| 方法 | 路径 | 功能 |
|------|------|------|
| GET | `/` | 返回 API 基本信息 |
| GET | `/health` | 健康检查（ES、Milvus 连接状态） |
| GET | `/stats` | 索引与集合统计信息 |
| POST | `/search` | 搜索（支持分页，中文自动翻译，结果缓存） |
| POST | `/generate_answer` | 根据检索论文生成回答（支持 answer 缓存） |
| POST | `/similar` | 根据论文 ID 获取相似论文 |
| POST | `/feedback` | 保存用户反馈到 jsonl |

---

## 五、使用方式

**启动 API 服务：**
```bash
python backend.py --api_base_url <URL> --reranker_base_url <URL>
# 或
python -m scripts.run_cli --api_base_url <URL> --reranker_base_url <URL>
# 或（依赖环境变量）
uvicorn backend:app --host 0.0.0.0 --port 5000
```

**命令行检索：**
```bash
python backend.py --query_text "machine learning" --api_base_url <URL> --reranker_base_url <URL>
```
