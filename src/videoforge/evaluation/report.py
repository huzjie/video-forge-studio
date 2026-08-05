"""Report builders - converts evaluation data into human-readable reports."""
from __future__ import annotations

from typing import Any


def build_report(metrics: dict[str, Any], passed: bool) -> str:
    """Build a markdown report from metric dict."""
    lines = [
        "# 视频质量评测报告",
        "",
        f"**综合评分**: {metrics.get('overall', 0.0):.2f} / 1.00",
        f"**结论**: {'✅ 通过' if passed else '❌ 未通过'}",
        "",
        "## 分项指标",
    ]
    for key in ("structure", "motion", "prompt", "resolution", "duration"):
        lines.append(f"- **{key}**: {metrics.get(key, 0.0):.2f}")
    issues = metrics.get("issues") or []
    if issues:
        lines.append("")
        lines.append("## 问题清单")
        lines.extend(f"- {i}" for i in issues)
    return "\n".join(lines)


def render_report_markdown(report: str) -> str:
    """Passthrough; kept for API symmetry (HTML renderers can hook here)."""
    return report


__all__ = ["build_report", "render_report_markdown"]
