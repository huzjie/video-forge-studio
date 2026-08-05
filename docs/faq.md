# FAQ

## 1. 没有任何 API Key 能运行吗？

可以。`mock` 引擎内置且恒可用，无需任何外部配置即可跑通完整流水线
（登录 → 项目 → 剧本 → 任务 → 视频 → 评测）。适合本地开发与 CI。

## 2. mock 生成的视频能播放吗？

mock 引擎生成的是**程序化 MP4 容器**（含 ftyp/moov/mdat 与自定义元数据 box），
用于验证流水线与评测逻辑。真实可看的视频需要接入真实引擎并配置 API Key。

## 3. 如何接入 DeepSeek / OpenAI 做剧本创作？

配置任意 OpenAI 兼容 LLM 端点即可：

```bash
VIDEOFORGE_LLM_API_KEY=sk-xxx
VIDEOFORGE_LLM_BASE_URL=https://api.deepseek.com/v1
VIDEOFORGE_LLM_MODEL=deepseek-chat
```

未配置时自动降级为内置模板引擎（离线可用）。

## 4. 任务一直停留在 running？

- 检查是否配置了 Redis（Celery 模式）—— 未配置时使用内联执行；
- 运行 `videoforge jobs show <id>` 查看错误信息；
- 陈旧任务（>120 分钟）会被清理任务自动标记失败。

## 5. 如何切换 PostgreSQL？

```bash
VIDEOFORGE_DB_URL=postgresql+psycopg2://user:pass@host:5432/videoforge
alembic upgrade head
```

## 6. 前端页面 401 跳登录？

Token 过期（默认 1440 分钟），重新登录即可。可在 `.env` 调大
`VIDEOFORGE_ACCESS_TOKEN_EXPIRE_MINUTES`。

## 7. 如何添加新引擎？

见 [模型引擎接入指南](model-engines.md#编写自定义引擎)，实现 `BaseEngine`
并注册进 registry 即可。

## 8. 评测报告在哪里看？

- API：`GET /api/v1/evaluations/video/{id}/latest`
- CLI：`videoforge eval video <id>`
- Web：质量评测页

## 9. 上传文件大小限制？

默认 512MB（`VIDEOFORGE_MAX_UPLOAD_MB`）。Nginx 侧 `client_max_body_size` 已同步配置。

## 10. 生产部署建议？

见 [部署指南](deployment.md) 检查清单：强密钥、生产模式、托管数据库、
真实引擎 Key、CORS 收紧、对象存储替换。
