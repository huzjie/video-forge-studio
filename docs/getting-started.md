# 快速上手

本指南帮助你 10 分钟内跑通 VideoForge Studio 全流程。

## 环境要求

- Python >= 3.11
- Node.js >= 18（Web 控制台）
- Docker + Docker Compose（可选，生产部署）

## 安装

```bash
git clone https://github.com/huzjie/video-forge-studio.git
cd video-forge-studio

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

## 配置

```bash
cp .env.example .env
```

默认配置即可运行（SQLite + mock 引擎）。要启用真实视频引擎，在 `.env` 中填写 API Key。

## 初始化

```bash
export PYTHONPATH=src   # Windows PowerShell: $env:PYTHONPATH="src"

# 建表（dev 便捷方式；生产用 alembic upgrade head）
python -m videoforge.cli.commands.init db

# 创建管理员（默认 admin / admin12345）
python -m videoforge.cli.commands.init ensure-admin

# 生成演示数据
python -m videoforge.cli.commands.init seed-demo
```

## 启动服务

```bash
# API
uvicorn videoforge.main:app --reload --port 8000

# Web（另开终端）
cd web && npm install && npm run dev
```

## 第一支视频

1. 打开 Web 控制台 http://localhost:5173 ，使用 `admin / admin12345` 登录；
2. 进入「创作台」，输入提示词，选择引擎 `mock`，点击「生成视频」；
3. 任务将自动完成（mock 即时生成），页面刷新后可在「作品库」观看；
4. 点击「运行质量评测」查看 5 维评分报告。

> 提示：mock 引擎生成的视频为程序化 MP4 容器，用于验证流水线。
> 接入真实引擎后（如 MiniMax H3），产出为真实 AI 视频。

## 常见配置项速查

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| VIDEOFORGE_DB_URL | sqlite:///./data/videoforge.db | 数据库连接串 |
| VIDEOFORGE_ENGINES | mock,minimax_h3,... | 启用引擎列表 |
| VIDEOFORGE_OUTPUT_DIR | ./data/outputs | 视频输出目录 |
| VIDEOFORGE_ADMIN_EMAIL/PASSWORD | admin@videoforge.local/admin12345 | 管理员账号 |
| MINIMAX_API_KEY | (空) | MiniMax H3 密钥 |
