# CLI 手册

VideoForge Studio CLI（Typer + Rich）完整命令参考。

```bash
videoforge --help            # 总帮助
videoforge --verbose         # 调试日志
```

## init — 初始化

```bash
videoforge init db                   # 创建数据表（dev；生产用 alembic）
videoforge init ensure-admin         # 创建管理员
videoforge init seed-demo            # 生成演示项目+剧本
```

## generate — 视频生成

```bash
# 单条生成（可选 --wait 等待完成）
videoforge generate run \
  --prompt "a robot walking in neon city" \
  --engine mock \
  --width 1280 --height 720 \
  --duration 5 --seed 42 \
  --project 1 --user 1

# 剧本 → 分镜批量生成
videoforge generate storyboard \
  --project 1 --script 1 --engine mock
```

## script — 剧本

```bash
videoforge script generate --project 1 --topic "未来城市" --genre 科技宣传 --duration 30
videoforge script show 1
```

## jobs — 任务

```bash
videoforge jobs list --status running
videoforge jobs show <job-id>
videoforge jobs cancel <job-id>
```

## models — 引擎

```bash
videoforge models list
videoforge models health
```

## eval — 评测

```bash
videoforge eval video 1
videoforge eval list 1
```

## serve — 服务

```bash
videoforge serve api --port 8000 --reload
videoforge serve worker --queues default,generation,evaluation,cleanup -c 4
videoforge serve beat
```
