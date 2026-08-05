# 架构设计

本文档描述 VideoForge Studio 的系统架构、分层设计、关键机制与扩展点。

## 1. 总体分层

```
┌─────────────────────────────────────────────┐
│ 表现层  Web Console (React) / CLI / HTTP API │
├─────────────────────────────────────────────┤
│ 应用层  FastAPI 路由 (api/v1/*)             │
├─────────────────────────────────────────────┤
│ 业务层  Services (10 个)                    │
├─────────────────────────────────────────────┤
│ 领域层  Engines / LLM / Evaluation          │
├─────────────────────────────────────────────┤
│ 基础设施 SQLAlchemy(PG) / Redis / Celery /  │
│          本地文件存储 / Prometheus          │
└─────────────────────────────────────────────┘
```

依赖方向自上而下，领域层不依赖应用层 —— 保证引擎、评测等核心逻辑可独立测试与复用。

## 2. 关键设计决策

### 2.1 引擎抽象（插件式）
- `BaseEngine` 定义 `capabilities() / configured() / generate() / ping()` 四元接口。
- 新引擎只需继承 BaseEngine 并注册进 `engines/registry.py` 的实例列表。
- 统一 `GenerationRequest` / `GenerationResult` 数据契约，服务层零感知。

### 2.2 双模式任务执行
- 首选 **Celery 异步**：`GenerationService._dispatch()` 投递到 `generation` 队列。
- 兜底 **内联执行**：Redis 不可用时 `_schedule_inline()` 以 asyncio 后台任务执行，
  使 SQLite 本地开发零依赖即可跑通全链路。
- `_execute_job()` 为共享实现，Celery 任务与内联执行共用同一函数，避免逻辑分叉。

### 2.3 双模式 LLM
- `LLMClient` 遵循 OpenAI Chat Completions 契约。
- 未配置 LLM 时自动降级：提示词增强走 `STYLE_LEXICON` 规则词典，
  剧本创作走确定性模板引擎（分镜数=时长/5，含黄金比例种子链）。
- 保证平台在离线环境依然功能完整。

### 2.4 评测可替换
- `QualityChecker` 当前实现规则化 5 维指标（无需外部模型）。
- 接口返回 `metrics / overall_score / passed / report` 结构，
  生产环境可无缝替换为 VLM 视觉评分器。

## 3. 数据模型

| 表 | 说明 | 关键字段 |
| --- | --- | --- |
| users | 用户 | email/username/hashed_password/is_admin |
| projects | 创作项目 | name/owner_id/status/settings_json |
| scripts | 剧本 | project_id/title/content/scenes(meta) |
| generation_jobs | 生成任务 | engine/prompt/status/progress/video_id |
| videos | 视频成品 | engine/file_path/url/尺寸/时长 |
| evaluations | 评测结果 | video_id/overall_score/metrics_json/passed |
| prompt_templates | 提示词模板 | name/template/category/is_system |
| model_registry | 模型注册表 | name/engine/capabilities |
| assets | 参考素材 | project_id/kind/storage_path |

## 4. 状态机

```
pending → queued → running → succeeded
              ↓        ↓
           cancelled  failed
```

- 终端态：`succeeded / failed / cancelled`
- 清理任务将「运行超过 120 分钟」的 job 标记为 failed

## 5. 配置体系

全部配置经 `config/settings.py`（pydantic-settings）注入，`VIDEOFORGE_` 前缀 + `.env` 文件。
关键配置组：数据库、Redis/Celery、存储、引擎开关、LLM、评测阈值、CORS、分页。

## 6. 扩展点

| 扩展方向 | 操作 |
| --- | --- |
| 接入新视频引擎 | 新建 `engines/xxx.py`，实现 BaseEngine，注册进 registry |
| 新增 REST 端点 | 在 `api/v1/` 新建 router，挂入 `router.py` |
| 替换评测器 | 实现同签名 evaluate()，替换 `evaluation/quality_checker.py` |
| 换 LLM 供应商 | 任意 OpenAI 兼容端点，改 `.env` 即可 |
| 换对象存储 | 替换 `services/storage_service.py` 为 S3/OSS 实现 |
