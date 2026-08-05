"""Quality checker - orchestrates metrics computation and thresholding."""
from __future__ import annotations

import logging
from typing import Any

from videoforge.config.settings import get_settings
from videoforge.evaluation.metrics import MetricResult, compute_metrics

logger = logging.getLogger(__name__)


class QualityChecker:
    """Runs metrics and applies configured thresholds to a pass/fail verdict."""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def evaluate(
        self,
        file_path: str | None,
        expected_width: int | None,
        expected_height: int | None,
        expected_duration: float | None,
        prompt: str | None = None,
    ) -> dict[str, Any]:
        """Return evaluation dict: metrics, overall, passed, report."""
        metrics = compute_metrics(
            file_path=file_path,
            expected_width=expected_width,
            expected_height=expected_height,
            expected_duration=expected_duration,
            prompt=prompt,
        )
        passed = (
            metrics.overall_score >= self.settings.eval_threshold_structure
            and metrics.structure_score >= self.settings.eval_threshold_structure
        )
        report = self._build_report(metrics, passed)
        return {
            "method": "rule_based",
            "metrics": metrics.to_dict(),
            "overall_score": round(metrics.overall_score, 3),
            "passed": passed,
            "report": report,
        }

    def _build_report(self, metrics: MetricResult, passed: bool) -> str:
        lines = [
            "## 视频质量评测报告",
            "",
            f"- **综合评分**: {metrics.overall_score:.2f} / 1.00",
            f"- **结构完整性**: {metrics.structure_score:.2f}",
            f"- **运动合理性**: {metrics.motion_score:.2f}",
            f"- **提示词契合**: {metrics.prompt_score:.2f}",
            f"- **分辨率保真**: {metrics.resolution_score:.2f}",
            f"- **时长保真**: {metrics.duration_score:.2f}",
            f"- **文件大小**: {metrics.file_size_bytes or '-'} bytes",
            "",
            f"**结论**: {'✅ 通过' if passed else '❌ 未通过'}",
        ]
        if metrics.issues:
            lines.append("")
            lines.append("**问题清单**:")
            for issue in metrics.issues:
                lines.append(f"- {issue}")
        return "\n".join(lines)


__all__ = ["QualityChecker"]
