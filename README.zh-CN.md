> **语言 / Language**：[English](README.md) · **简体中文（本页）**
>
> 英文版为主文档，本页为中文副本。

<div align="center">

# 🎬 VideoForge Studio

**企业级开源视频生成智能创作与部署平台**

统一编排 MiniMax H3 / Alibaba Wan / Zhipu CogVideoX / Tencent HunyuanVideo 等开源视频生成模型，
以 LLM 提示词工程 + 异步任务队列 + 规则化质量评测 + Web 控制台，构建完整的 AI 视频生产流水线。

[![CI](https://github.com/huzjie/video-forge-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/huzjie/video-forge-studio/actions)
[![CodeQL](https://github.com/huzjie/video-forge-studio/actions/workflows/codeql.yml/badge.svg)](https://github.com/huzjie/video-forge-studio/actions)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](requirements.txt)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white)](web/package.json)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](docker/docker-compose.yml)

</div>

---

## 📌 背景：开源视频生成元年

2026 年 8 月，AI 视频生成进入「开源元年」拐点：

- **MiniMax H3**（138B 参数）正式开源，支持 2K 分辨率视频生成，消费级显卡可部署；
- **Qwen3.8-Max**（2.4T MoE）宣布 Max 级旗舰首次开源，上下文 100 万 Token；
- **DeepSeek-V4-Flash** 以单日 8 万亿 Token 调用量登顶 OpenRouter 全球榜首；
- 开源视频生成成本断崖式下降，自部署旗舰模型从「PPT 方案」变成「采购清单可勾选项」。

然而，接入开源视频模型仍面临三大工程难题：

| 痛点 | 说明 |
| --- | --- |
| **多引擎适配** | 每家模型 API 结构不同（任务轮询、签名、异步返回各异），切换成本高 |
| **提示词质量** | 短提示词产出效果差，缺乏系统化的提示词工程与剧本创作能力 |
| **生产级编排** | 缺任务队列、状态机、质量评测、部署运维，难以落地到业务 |

**VideoForge Studio 正是为解这三个问题而生** —— 一个开箱即用、可填配置直接运行的全栈视频生成平台。

---

## ✨ 核心特性

### 🧩 多引擎统一编排
- 抽象 `BaseEngine` 接口，**6 大引擎即插即用**：`mock`（离线演示）/ `minimax_h3` / `wan` / `cogvideo` / `hunyuan` / `openai_compatible`
- 统一请求/响应契约，`EngineRegistry` 自动发现与健康检查
- **Mock 引擎零依赖**：无任何 API Key 也能跑通「剧本 → 任务 → 视频 → 评测」全链路

### 🎭 LLM 提示词工程
- **剧本创作**：输入主题 → 生成含分镜、旁白、视觉提示词的结构化剧本
- **提示词增强**：短想法 → 电影级英文生成提示词（LLM 或离线规则词典双模式）
- **分镜故事板**：剧本 → 每镜独立生成任务，黄金比例种子链保持视觉连续性

### ⚙️ 生产级异步流水线
- **Celery + Redis** 异步任务队列，`generation` / `evaluation` / `cleanup` 分队列
- Job 状态机：`queued → running → succeeded / failed / cancelled`
- **内联执行兜底**：无 Redis 时自动降级为 asyncio 后台执行（本地开发零配置）
- 定时清理：陈旧任务自动失败、过期视频自动回收

### 📊 规则化质量评测
- 5 维指标：结构完整性 / 运动合理性 / 提示词契合 / 分辨率保真 / 时长保真
- 加权综合评分 + 通过阈值 + Markdown 评测报告，全部持久化
- 评测报告可供 API / Web / CLI 三方查询

### 🖥️ 完整人机界面
- **Web 控制台**（React 18 + TypeScript + Vite + Zustand）：总览 / 项目 / 创作台 / 任务队列 / 作品库 / 模型引擎 / 质量评测 / 设置
- **CLI**（Typer + Rich）：`videoforge generate / script / jobs / models / eval / serve` 全套命令
- **RESTful API**：OAuth2 JWT 认证、分页、OpenAPI 文档（`/docs`）

### 🚀 企业级部署
- Docker Compose 一键起全套（PostgreSQL + Redis + API + Worker + Nginx）
- Kubernetes 清单：Deployment / Service / HPA / Ingress / PVC
- GitHub Actions：CI（lint + typecheck + test + coverage）、镜像构建（多架构）、CodeQL、Release
- Prometheus 指标、OpenTelemetry 依赖就绪

---

## 🏗️ 技术架构

```
                         ┌─────────────────────────────────────────┐
                         │              Web Console (React)         │
                         │      总览 / 创作台 / 任务 / 作品库         │
                         └───────────────────┬─────────────────────┘
                                             │ HTTP (JWT)
┌────────────────────────────────────────────▼──────────────────────────┐
│                         FastAPI (videoforge.main)                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │ auth     │ │ projects │ │ scripts  │ │ jobs     │ │ videos   │   │
│  │ models   │ │ prompts  │ │ eval     │ │ assets   │ │ health   │   │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └──────────┘   │
└───────┼────────────┼────────────┼────────────┼───────────────────────┘
        │            │            │            │
        ▼            ▼            ▼            ▼
  ┌──────────┐ ┌──────────┐ ┌──────────────────┐ ┌──────────────────┐
  │ Services │ │ LLM 层    │ │   EngineRegistry  │ │  Evaluation       │
  │ (业务逻辑)│ │ 剧本/增强 │ │ ┌──────────────┐ │ │  规则化 5 维评测   │
  └────┬─────┘ └──────────┘ │ │ Mock (离线)    │ │  + Markdown 报告   │
       │                    │ │ MiniMax H3    │ └──────────────────┘
       ▼                    │ │ Wan / CogVideo │
  ┌──────────┐              │ │ Hunyuan / OAI  │
  │ Celery   │              │ └──────────────┘
  │ Worker   │              └──────────────────┘
  └────┬─────┘
       ▼
  ┌──────────────┐   ┌──────────────┐   ┌──────────────────┐
  │ PostgreSQL    │   │ Redis        │   │ 本地存储 outputs/ │
  │ (SQLAlchemy)  │   │ (broker)     │   │ uploads (媒体)    │
  └──────────────┘   └──────────────┘   └──────────────────┘
```

### 模块划分

```
src/videoforge/
├── main.py            # FastAPI 入口（CORS / 静态媒体 / 路由挂载）
├── config/            # pydantic-settings 配置 + 常量 + 日志
├── api/v1/            # 10 组 REST 路由（auth/users/projects/scripts/prompts/
│                      #   jobs/videos/models/evaluations/assets）
├── core/              # 安全（JWT/bcrypt）、分页、生命周期
├── db/                # SQLAlchemy 2.0 异步引擎 + 9 个 ORM 模型
├── schemas/           # Pydantic v2 请求/响应契约
├── services/          # 10 个业务服务（auth/user/project/script/prompt/
│                      #   generation/video/model/evaluation/storage）
├── engines/           # 引擎抽象 + 注册表 + 6 个引擎适配器
├── llm/               # LLM 客户端 + 提示词增强 + 剧本 + 分镜
├── evaluation/        # 规则化评测（指标/检查器/报告/内容分析）
├── workers/           # Celery 应用 + generation/evaluation/cleanup 任务
├── cli/               # Typer CLI（init/generate/script/jobs/models/eval/serve）
└── utils/             # ID/文件/媒体/校验/重试工具
```

---

## 🚀 快速开始

### 方式一：本地开发（推荐，零外部依赖）

```bash
# 1. 克隆并安装
git clone https://github.com/huzjie/video-forge-studio.git
cd video-forge-studio
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

# 2. 配置环境（默认 SQLite + mock 引擎，无需任何修改即可运行）
cp .env.example .env

# 3. 初始化数据库 + 管理员 + 演示数据
export PYTHONPATH=src
python -m videoforge.cli.commands.init db
python -m videoforge.cli.commands.init ensure-admin
python -m videoforge.cli.commands.init seed-demo

# 4. 启动 API
uvicorn videoforge.main:app --reload --port 8000
# 打开 http://localhost:8000/docs （Swagger UI）

# 5. 启动 Web 控制台（另开终端）
cd web
npm install
npm run dev
# 打开 http://localhost:5173 （默认账号 admin / admin12345）
```

> 💡 未配置任何视频引擎 API Key 时，平台自动使用 **mock 引擎** 离线运行完整流水线 ——
> 你可以立即在创作台提交任务，体验「任务 → 视频 → 评测」全流程。

### 方式二：Docker Compose（生产就绪）

```bash
export VIDEOFORGE_SECRET_KEY=$(openssl rand -hex 32)
docker compose -f docker/docker-compose.yml up -d
# Web:  http://localhost:8080
# API:  http://localhost:8000/docs
```

### 方式三：Kubernetes

```bash
kubectl create namespace videoforge
kubectl apply -f k8s/
kubectl create secret generic videoforge-secrets \
  --from-literal=VIDEOFORGE_SECRET_KEY='your-secret' \
  --from-literal=VIDEOFORGE_DB_PASSWORD='your-db-pass' -n videoforge
```

---

## 🎯 快速体验：3 分钟生成一个视频

```bash
# 1. 生成剧本（模板引擎，离线可用）
videoforge script generate --project 1 --topic "未来城市" --genre 科技宣传

# 2. 生成视频（mock 引擎，即刻完成）
videoforge generate run --prompt "A futuristic city with flying cars at night, cinematic" --engine mock

# 3. 查看任务
videoforge jobs list

# 4. 质量评测
videoforge eval video 1

# 5. 查看引擎
videoforge models list
videoforge models health
```

或通过 API：

```bash
# 登录获取 Token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=admin&password=admin12345" | jq -r .access_token)

# 提交生成任务
curl -s -X POST http://localhost:8000/api/v1/jobs \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"engine":"mock","prompt":"a robot walking in neon city","parameters":{"duration_seconds":5}}'
```

---

## 🔌 接入真实视频引擎

在 `.env` 中填写对应 API Key 即自动启用：

| 引擎 | 环境变量 | 说明 |
| --- | --- | --- |
| MiniMax H3 | `MINIMAX_API_KEY` | MiniMax 开放平台，138B 开源视频模型 |
| Alibaba Wan | `WAN_API_KEY` | DashScope，Wan2.2 t2v/i2v |
| Zhipu CogVideoX | `COGVIDEO_API_KEY` | BigModel 平台，cogvideox-flash |
| Tencent Hunyuan | `HUNYUAN_API_KEY` | 混元视频 API |
| OpenAI 兼容 | `OPENAI_COMPATIBLE_API_BASE/MODEL` | vLLM/SGLang 视频端点或自建网关 |
| LLM（剧本/增强） | `VIDEOFORGE_LLM_API_KEY/BASE_URL/MODEL` | 任意 OpenAI 兼容 LLM |

```bash
# 示例：启用 MiniMax H3
echo 'MINIMAX_API_KEY=你的Key' >> .env
# 示例：启用 LLM 剧本创作
echo 'VIDEOFORGE_LLM_API_KEY=你的Key' >> .env
echo 'VIDEOFORGE_LLM_BASE_URL=https://api.deepseek.com/v1' >> .env
echo 'VIDEOFORGE_LLM_MODEL=deepseek-chat' >> .env
```

引擎优先级由 `VIDEOFORGE_ENGINES` 控制（默认全开，`mock` 永远可用作兜底）。

---

## 📚 文档导航

| 文档 | 说明 |
| --- | --- |
| [架构设计](docs/architecture.md) | 系统分层、模块职责、数据模型、扩展点 |
| [快速上手](docs/getting-started.md) | 安装部署、配置项、第一支视频 |
| [API 参考](docs/api-reference.md) | 全部 REST 端点与示例 |
| [模型引擎](docs/model-engines.md) | 6 大引擎接入指南与参数说明 |
| [提示词工程](docs/prompt-engineering.md) | 剧本/增强/分镜的用法与最佳实践 |
| [质量评测](docs/evaluation.md) | 评测指标、阈值、报告解读 |
| [部署指南](docs/deployment.md) | Docker / K8s / 生产配置 / 监控 |
| [CLI 手册](docs/cli.md) | 全部 CLI 命令参考 |
| [FAQ](docs/faq.md) | 常见问题排查 |
| [贡献指南](CONTRIBUTING.md) | 如何参与贡献 |

---

## 🧪 测试

```bash
# 全量测试（单元 + 集成 + API）
pytest tests/ -v --cov=videoforge --cov-report=term-missing

# 冒烟测试（HTTP 全链路：auth → project → script → job → video → eval）
python scripts/smoke_test.py
```

测试覆盖：配置解析、安全（密码/JWT）、工具函数、提示词增强、剧本模板、分镜、
评测指标、Mock 引擎、引擎注册表、认证/项目/脚本/任务/视频/评测 API 全链路。

---

## 📊 数据模型

```
users ─┬─< projects ─┬─< scripts
       │             ├─< generation_jobs ─┬─< videos ─┬─< evaluations
       │             │                    │            │
       │             └─< assets           └─┘          └─┘
       └─┬─< videos ─┘
         └─< generation_jobs

prompt_templates / model_registry 为独立注册表
```

---

## 🛡️ 安全

- JWT（HS256）+ bcrypt 密码哈希；OAuth2 Password 流
- 上传文件路径穿越防护、大小限制（默认 512MB）
- Admin 权限隔离（用户管理 / 模型注册需管理员）
- `.env` 不入库、Secret 走 K8s Secret；CodeQL 每日扫描
- Dependabot 自动更新 Python / npm / Actions 依赖

---

## 📄 License

[Apache License 2.0](LICENSE) — 免费商用，欢迎二次开发。

## 🤝 致谢

- MiniMax H3 / Alibaba Wan / Zhipu CogVideoX / Tencent HunyuanVideo 开源社区
- FastAPI / SQLAlchemy / Celery / React 等优秀开源项目

---

<div align="center">
<b>VideoForge Studio</b> · 让每一支 AI 视频都有工程化的生产管线
</div>
