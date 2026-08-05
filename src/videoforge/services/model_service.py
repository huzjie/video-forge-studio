"""Model registry service - engine discovery and capability reporting."""
from __future__ import annotations

import json
import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.db.models.model_registry import ModelRegistry
from videoforge.engines.registry import EngineRegistry
from videoforge.schemas.model import ModelRegistryCreate

logger = logging.getLogger(__name__)


class ModelService:
    """Surfaces engine registry state through the API."""

    def __init__(self) -> None:
        self.registry = EngineRegistry()

    def list_models(self) -> list[dict]:
        """All registered engines with capability details."""
        return [engine.to_dict() for engine in self.registry.available()]

    def list_enabled(self) -> list[dict]:
        return [engine.to_dict() for engine in self.registry.enabled()]

    async def health(self) -> list[dict]:
        return await self.registry.health()

    @staticmethod
    async def db_list(session: AsyncSession) -> list[ModelRegistry]:
        result = await session.execute(
            select(ModelRegistry).order_by(ModelRegistry.name)
        )
        return list(result.scalars().all())

    @staticmethod
    async def db_create(
        session: AsyncSession, data: ModelRegistryCreate
    ) -> ModelRegistry:
        entry = ModelRegistry(
            name=data.name,
            engine=data.engine,
            description=data.description,
            capabilities_json=json.dumps(data.capabilities)
            if data.capabilities
            else None,
            is_enabled=True,
        )
        session.add(entry)
        await session.commit()
        await session.refresh(entry)
        return entry


__all__ = ["ModelService"]
