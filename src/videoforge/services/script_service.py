"""Script (story) service."""
from __future__ import annotations

import json
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.db.models.script import Script
from videoforge.llm.script_writer import ScriptWriter
from videoforge.schemas.script import ScriptCreate

logger = logging.getLogger(__name__)


class ScriptService:
    @staticmethod
    async def create(
        session: AsyncSession, user_id: int, data: ScriptCreate
    ) -> Script:
        script = Script(
            project_id=data.project_id,
            title=data.title,
            genre=data.genre,
            content=data.content,
            language=data.language,
            metadata_json=json.dumps(data.metadata, ensure_ascii=False)
            if data.metadata
            else None,
        )
        session.add(script)
        await session.commit()
        await session.refresh(script)
        return script

    @staticmethod
    async def generate_and_create(
        session: AsyncSession,
        user_id: int,
        project_id: int,
        topic: str,
        genre: str,
        duration_seconds: float,
        language: str,
    ) -> Script:
        """Generate a script (LLM or template) and persist it."""
        writer = ScriptWriter()
        data = await writer.generate(
            topic=topic,
            genre=genre,
            duration_seconds=duration_seconds,
            language=language,
        )
        script = Script(
            project_id=project_id,
            title=data["title"],
            genre=genre,
            content=data["content"],
            language=language,
            metadata_json=json.dumps(
                {"scenes": data["scenes"], "topic": topic}, ensure_ascii=False
            ),
        )
        session.add(script)
        await session.commit()
        await session.refresh(script)
        return script

    @staticmethod
    async def list_for_project(
        session: AsyncSession, project_id: int, skip: int = 0, limit: int = 50
    ) -> list[Script]:
        result = await session.execute(
            select(Script)
            .where(Script.project_id == project_id)
            .order_by(Script.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    @staticmethod
    async def get(session: AsyncSession, script_id: int) -> Script | None:
        return await session.get(Script, script_id)

    @staticmethod
    async def scenes(script: Script) -> list[dict]:
        """Decode the scenes metadata of a script."""
        if not script.metadata_json:
            return []
        try:
            meta = json.loads(script.metadata_json)
            return meta.get("scenes") or []
        except json.JSONDecodeError:
            return []


__all__ = ["ScriptService"]
