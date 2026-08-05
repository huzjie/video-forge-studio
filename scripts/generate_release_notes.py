"""Generate GitHub release notes from git tags & commits."""
from __future__ import annotations

import subprocess
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    result = subprocess.run(
        ["git", "log", "--oneline", "--no-merges", "-30"],
        cwd=str(root),
        capture_output=True,
        text=True,
    )
    commits = result.stdout.strip().splitlines()

    print("# VideoForge Studio - Release Notes")
    print()
    print("## What's Changed")
    print()
    for line in commits[:20]:
        print(f"- {line}")
    print()
    print("## Highlights")
    print()
    print("- 多引擎视频生成编排: MiniMax H3 / Wan / CogVideoX / HunyuanVideo / Mock")
    print("- LLM 提示词增强 + 剧本分镜生成")
    print("- 异步任务队列 (Celery) 与内联执行双模式")
    print("- 规则化质量评测与报告")
    print("- Web 控制台 (React) + CLI (Typer) + Docker/K8s 全套部署")


if __name__ == "__main__":
    main()
