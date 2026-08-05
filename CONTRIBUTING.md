# 贡献指南

感谢你关注 VideoForge Studio！请阅读并遵循以下约定参与贡献。

## 开发环境

```bash
pip install -r requirements-dev.txt
pre-commit install
```

## 代码规范

- Python: ruff（E/F/W/I/UP/B 规则集，line-length 110）+ mypy 严格检查
- 前端: TypeScript strict + tsc --noEmit
- 提交前运行：`make lint && make typecheck && make test`

## 分支与提交

- 从 `main` 切出功能分支：`feature/xxx`、`fix/xxx`
- 提交信息遵循 Conventional Commits：`feat:`, `fix:`, `docs:`, `test:`, `refactor:`

## 新增引擎

1. `src/videoforge/engines/xxx.py` 实现 `BaseEngine`
2. `engines/registry.py` 注册
3. 单元测试 `tests/unit/test_xxx.py`
4. 更新 `docs/model-engines.md` 与 `.env.example`

## 新增 API

1. `api/v1/xxx.py` 新建 router
2. `schemas/` 定义请求/响应
3. `services/` 实现业务逻辑
4. `tests/api/test_xxx.py` 覆盖
5. 挂载到 `api/v1/router.py`，更新 `docs/api-reference.md`

## 测试要求

- 新增逻辑必须有对应测试（单元 ≥ 集成 ≥ API）
- `pytest tests/` 全绿
- 覆盖关键路径：认证、生成流水线、评测

## 文档

- 用户可见变更同步更新对应 docs 文档
- README 徽章与特性清单保持最新
