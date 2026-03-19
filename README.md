# DeepShovel

一个面向科研场景的多模块仓库，当前包含：

- `Idea_searcher`：油气领域文献混合检索与问答（React + FastAPI + ES + Milvus）
- `deepreport`：科研选题/报告生成前端（Vue 2）
- `parse_docs`：AceParse 文献结构化解析数据与模型代码
- `extract_triplets`：地质文本三元组/五元组抽取与结果导出脚本

---

## 仓库结构

```text
DeepShovel/
├── README.md
├── Idea_searcher/      # 文献检索系统（前后端一体）
├── deepreport/         # DeepReport 前端（Vue2）
├── parse_docs/         # AceParse 数据与训练/推理脚本
└── extract_triplets/   # 地质知识抽取脚本
```

---

## 1) Idea_searcher（重点可运行项目）

### 功能简介

- 混合检索：Elasticsearch 关键词检索 + Milvus 向量检索 + Reranker 重排
- 中文查询翻译：中文输入可自动翻译后检索
- AI 回答生成：基于检索论文生成简要答案
- 相似论文检索：基于论文 ID 查找相似文献
- 结果筛选与导出：支持分页、统计、反馈记录

### 技术栈

- 前端：React + Vite + TypeScript
- 后端：Python + FastAPI
- 检索基础设施：Elasticsearch、Milvus

### 关键接口

- `GET /health`：服务健康检查
- `GET /stats`：检索统计信息
- `POST /search`：主检索接口
- `POST /generate_answer`：基于结果生成答案
- `POST /similar`：查找相似论文
- `POST /feedback`：保存用户反馈

### 本地启动

1. 准备环境变量

```bash
cd Idea_searcher
cp .env.example .env
```

2. 配置 `.env`（至少以下项）

- `ES_HOST` / `ES_PORT` / `ES_INDEX_NAME`
- `MILVUS_HOST` / `MILVUS_PORT` / `MILVUS_COLLECTION_NAME`
- `API_BASE_URL` / `API_KEY`
- `RERANKER_BASE_URL` / `RERANKER_API_KEY`

3. 安装前端依赖并启动前端

```bash
npm install
npm run dev
```

4. 启动后端

```bash
python backend.py
```

默认后端端口 `5000`，文档地址通常为 `http://127.0.0.1:5000/docs`。

### 脚本

- `scripts/start_dev.sh`：开发环境一键启动（前后端）
- `scripts/start_prod.sh`：生产模式构建 + 启动
- `scripts/check_status.sh`：检查前后端/ES/Milvus状态
- `scripts/stop_all.sh`：停止相关服务

---

## 2) deepreport（Vue2 前端）

该目录是 DeepReport 前端工程，包含多种可视化组件与页面路由。

### 本地运行

```bash
cd deepreport
npm install
npm run serve
```

### 生产构建

```bash
npm run build
```

说明：该项目通过 `vue.config.js` 中代理将 `/api` 转发至后端地址（由 `VUE_APP_BACKEND_URL` 控制）。

---

## 3) parse_docs（AceParse 数据与模型）

该目录包含 AceParse 数据构建流程、训练与推理脚本，以及对比评测脚本。

主要内容：

- `dataset/`：数据下载、LaTeX 合成、PDF 生成、图片裁剪、数据集切分
- `model/train_acaparser.py`：训练脚本
- `model/inference_acaparser.py`：推理脚本
- `pipeline.sh`：流程脚本

建议优先阅读 `parse_docs/README.md` 获取完整论文背景与标准流程。

---

## 4) extract_triplets（地质知识抽取）

用于从解析后的文献文本抽取关系/数据三元组（及增强后的五元组），并关联图表路径、导出 CSV/XLSX。

主要脚本：

- `5extract.py`：核心抽取流程
- `get_mkg.py`：补充图/表路径并整理结果
- `json_to_csv_xlsx.py`：JSON 转 CSV/XLSX

---

## 推荐使用流程

如果你主要做检索系统开发，建议按下面顺序：

1. 先跑通 `Idea_searcher`（前端 + 后端 + ES + Milvus）
2. 再联调 `deepreport`（如果你需要旧版/并行前端）
3. 需要数据构建或模型训练时，再进入 `parse_docs`
4. 需要知识图谱抽取时，使用 `extract_triplets`

---

## 开发注意事项

- 本仓库包含多个相互独立子项目，建议分别安装依赖、分别维护运行环境。
- `Idea_searcher` 依赖外部服务（Elasticsearch、Milvus、向量/重排 API）；未配置时后端无法完整工作。
- 提交前请检查密钥与环境文件，避免将真实密钥写入仓库。
- `extract_triplets/5extract.py` 当前存在硬编码 API Key 示例，强烈建议立即改为读取环境变量后再使用。

---

## 许可证

- `deepreport` 目录下为 `AGPL-3.0`（见 `deepreport/LICENSE`）。
- `parse_docs` 目录下包含其独立许可证与引用说明（见 `parse_docs/LICENSE`、`parse_docs/README.md`）。
- 其余模块请根据各目录内说明与后续补充约定执行。
