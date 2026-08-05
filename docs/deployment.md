# 部署指南

## Docker Compose（推荐生产）

```bash
# 1. 配置密钥
export VIDEOFORGE_SECRET_KEY=$(openssl rand -hex 32)

# 2. 启动全套服务（PostgreSQL + Redis + API + Worker + Nginx）
docker compose -f docker/docker-compose.yml up -d --build

# 3. 验证
curl http://localhost:8000/api/v1/health/live
```

服务拓扑：

| 服务 | 端口 | 说明 |
| --- | --- | --- |
| web | 8080 | Nginx 静态站点 + API 反向代理 |
| api | 8000 | FastAPI（4 workers，entrypoint 自动迁移+建管理员） |
| worker | - | Celery（4 队列，concurrency=4） |
| postgres | 5432 | 主数据库 |
| redis | 6379 | 任务代理/结果后端 |

媒体文件通过命名卷持久化（outputs / uploads）。

## Kubernetes

```bash
# 1. 创建命名空间与资源
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl create secret generic videoforge-secrets \
  --from-literal=VIDEOFORGE_SECRET_KEY='...' \
  --from-literal=VIDEOFORGE_DB_PASSWORD='...' \
  --from-literal=MINIMAX_API_KEY='...' -n videoforge

# 2. 部署（自动应用所有 deployment/service/pvc/ingress/hpa）
kubectl apply -f k8s/ -n videoforge

# 3. 扩容验证
kubectl get hpa -n videoforge
```

特性：
- API / Web 双副本 + HPA（CPU 65%、内存 75% 自动伸缩）
- Worker HPA 按 CPU 伸缩（2~20 副本）
- ReadWriteMany PVC（视频输出共享）
- Ingress + cert-manager TLS
- 安全上下文（runAsNonRoot）

## CI/CD（GitHub Actions）

| 工作流 | 触发 | 内容 |
| --- | --- | --- |
| ci.yml | push/PR | ruff + mypy + pytest(Postgres/Redis 服务) + 前端 tsc/build + coverage |
| docker-build.yml | main/tag | 三镜像多架构构建（amd64/arm64）推 GHCR |
| codeql.yml | 每日/PR | Python + JS 安全扫描 |
| release.yml | tag v* | 生成 release notes + 发布 |

## 生产环境检查清单

- [ ] `VIDEOFORGE_SECRET_KEY` 使用强随机值
- [ ] `VIDEOFORGE_ENV=production`、`VIDEOFORGE_DEBUG=false`
- [ ] PostgreSQL 使用托管服务（RDS/CloudSQL）或 operator 管理
- [ ] 更换默认管理员密码（admin/admin12345）
- [ ] 配置真实引擎 API Key（`MINIMAX_API_KEY` 等）
- [ ] CORS 白名单收紧为实际域名
- [ ] 对象存储替换（S3/OSS）按需
- [ ] 启用 Prometheus 抓取 `/api/v1/health/metrics`

## 监控与运维

- 就绪探针：`/api/v1/health/ready`（含 DB/Redis 健康检查）
- 运行指标：`/api/v1/health/metrics`
- 定时任务：陈旧任务清理（30min）、过期视频回收（每日）
- 日志：结构化输出，Celery 任务级日志
