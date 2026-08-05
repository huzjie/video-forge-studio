# 变更日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 与
[Semantic Versioning](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-08-05

### 新增
- 🧩 六引擎统一编排：Mock / MiniMax H3 / Wan / CogVideoX / HunyuanVideo / OpenAI 兼容
- 🎭 LLM 提示词工程：剧本创作、提示词增强、分镜故事板（LLM + 模板双模式）
- ⚙️ 异步任务流水线：Celery 分队列 + 内联执行兜底 + 状态机 + 定时清理
- 📊 规则化质量评测：5 维指标、加权评分、Markdown 报告
- 🖥️ Web 控制台（React 18 + TS + Vite）：8 大功能页面
- 🔧 CLI 工具（Typer）：init / generate / script / jobs / models / eval / serve
- 🔐 JWT 认证 + bcrypt + 管理员隔离
- 🚀 Docker Compose + K8s 清单 + GitHub Actions（CI/镜像/CodeQL/Release）
- 📚 全套文档（架构/上手/API/引擎/提示词/评测/部署/CLI/FAQ）

### 技术
- FastAPI + SQLAlchemy 2.0 异步 + Alembic 迁移
- Pydantic v2 配置与校验，10 个服务、9 个数据模型
- 33 个测试用例覆盖单元/集成/API 全链路
