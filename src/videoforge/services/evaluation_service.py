"""Evaluation service - runs quality checks and persists results."""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.db.models.evaluation import Evaluation
from videoforge.db.models.video import Video
from videoforge.evaluation.quality_checker import QualityChecker

logger = logging.getLogger(__name__)


class EvaluationService:
    @staticmethod
    async def evaluate_video(
        session: AsyncSession, video: Video
    ) -> Evaluation:
        """Run rule-based evaluation for a video and persist the result."""
        checker = QualityChecker()
        prompt_meta = None
        if video.metadata_json:
            try:
                prompt_meta = json.loads(video.metadata_json).get("prompt")
            except json.JSONDecodeError:
                pass

        result = await checker.evaluate(
            file_path=video.file_path,
            expected_width=video.width,
            expected_height=video.height,
            expected_duration=video.duration_seconds,
            prompt=prompt_meta,
        )

        evaluation = Evaluation(
            video_id=video.id,
            job_id=video.job_id,
            method=result["method"],
            overall_score=result["overall_score"],
            metrics_json=json.dumps(result["metrics"], ensure_ascii=False),
            report=result["report"],
            passed=result["passed"],
            created_at=datetime.now(timezone.utc),
        )
        session.add(evaluation)
        await session.commit()
        await session.refresh(evaluation)
        return evaluation

    @staticmethod
    async def get_for_video(
        session: AsyncSession, video_id: int
    ) -> Evaluation | None:
        result = await session.execute(
            select(Evaluation)
            .where(Evaluation.video_id == video_id)
            .order_by(Evaluation.id.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_for_video(
        session: AsyncSession, video_id: int, limit: int = 20
    ) -> list[Evaluation]:
        result = await session.execute(
            select(Evaluation)
            .where(Evaluation.video_id == video_id)
            .order_by(Evaluation.id.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    @staticmethod
    def metrics_dict(evaluation: Evaluation) -> dict:
        if not evaluation.metrics_json:
            return {}
        try:
            return json.loads(evaluation.metrics_json)
        except json.JSONDecodeError:
            return {}


__all__ = ["EvaluationService"]
