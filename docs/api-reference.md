# API 参考

Base URL: `/api/v1` · 认证: `Authorization: Bearer <token>` · 文档: `/docs` (Swagger)

## 认证

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | /auth/register | 注册 `{email, username, password, full_name?}` |
| POST | /auth/login | OAuth2 表单 `username, password` → `{access_token}` |
| POST | /auth/change-password | 修改密码 `{old_password, new_password}` |

## 用户

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| GET | /users/me | 登录 | 当前用户 |
| PUT | /users/me | 登录 | 更新资料 |
| GET | /users | 管理员 | 用户列表（分页） |
| GET | /users/{id} | 管理员 | 用户详情 |
| DELETE | /users/{id} | 管理员 | 停用用户 |

## 项目

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | /projects | 创建 `{name, description?, settings?}` |
| GET | /projects | 我的项目（分页） |
| GET | /projects/{id} | 详情（含 video_count/job_count） |
| PUT | /projects/{id} | 更新 |
| DELETE | /projects/{id} | 删除 |

## 剧本

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | /scripts | 手动创建剧本 |
| POST | /scripts/generate | AI 生成 `{project_id, topic, genre, duration_seconds, language}` |
| GET | /scripts/project/{pid} | 项目下剧本列表 |
| GET | /scripts/{id} | 剧本详情 |

## 提示词

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | /prompts/enhance | 增强 `{prompt, style, negative_prompt}` → `{enhanced_prompt, negative_prompt, method}` |
| GET/POST/PUT/DELETE | /prompts/templates | 模板管理 |

## 任务

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | /jobs | 提交生成 `{engine, prompt, negative_prompt?, parameters?}` → 202 |
| GET | /jobs | 列表（分页，`?status=` 过滤） |
| GET | /jobs/{id} | 详情（status/progress/video_id） |
| POST | /jobs/{id}/cancel | 取消 |

参数示例：
```json
{
  "engine": "minimax_h3",
  "prompt": "a futuristic city skyline at night with neon lights, cinematic",
  "parameters": {
    "width": 1280,
    "height": 720,
    "duration_seconds": 5,
    "fps": 24,
    "seed": 42
  }
}
```

## 视频

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /videos | 列表（分页，`?engine=&project_id=`） |
| GET | /videos/{id} | 详情 |
| PUT | /videos/{id} | 更新标题/URL |
| DELETE | /videos/{id} | 删除（含文件） |
| GET | /videos/{id}/file | 下载视频文件 |

## 评测

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | /evaluations/video/{vid} | 触发评测（创建新记录） |
| GET | /evaluations/video/{vid} | 评测历史 |
| GET | /evaluations/video/{vid}/latest | 最新评测 |

## 模型引擎

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /models | 全部引擎能力列表 |
| GET | /models/enabled | 启用引擎 |
| GET | /models/health | 引擎健康检查 |
| POST | /models | 注册模型（管理员） |

## 素材

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | /assets | 上传（multipart: project_id, kind, file） |
| GET | /assets?project_id= | 列表 |
| DELETE | /assets/{id}?project_id= | 删除 |

## 健康检查

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /health/live | 存活探针 |
| GET | /health/ready | 就绪探针（含 DB/Redis 检查） |
| GET | /health/metrics | 运行时指标 |
