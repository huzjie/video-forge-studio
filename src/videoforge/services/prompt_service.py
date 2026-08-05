"""Prompt template & enhancement service."""
from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.db.models.prompt_template import PromptTemplate
from videoforge.llm.prompt_enhancer import PromptEnhancer
from videoforge.schemas.prompt import PromptTemplateCreate, PromptTemplateUpdate

logger = logging.getLogger(__name__)


class PromptService:
    @staticmethod
    async def list_templates(
        session: AsyncSession, category: str | None = None
    ) -> list[PromptTemplate]:
        stmt = select(PromptTemplate).order_by(PromptTemplate.name)
        if category:
            stmt = stmt.where(PromptTemplate.category == category)
        result = await session.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def create_template(
        session: AsyncSession, data: PromptTemplateCreate
    ) -> PromptTemplate:
        existing = await session.execute(
            select(PromptTemplate).where(PromptTemplate.name == data.name)
        )
        if existing.scalar_one_or_none() is not None:
            raise ValueError(f"Template '{data.name}' already exists")
        template = PromptTemplate(
            name=data.name,
            description=data.description,
            template=data.template,
            category=data.category,
            is_system=False,
        )
        session.add(template)
        await session.commit()
        await session.refresh(template)
        return template

    @staticmethod
    async def update_template(
        session: AsyncSession,
        template: PromptTemplate,
        data: PromptTemplateUpdate,
    ) -> PromptTemplate:
        if data.description is not None:
            template.description = data.description
        if data.template is not None:
            template.template = data.template
        if data.category is not None:
            template.category = data.category
        await session.commit()
        await session.refresh(template)
        return template

    @staticmethod
    async def delete_template(session: AsyncSession, template: PromptTemplate) -> None:
        if template.is_system:
            raise ValueError("System templates cannot be deleted")
        await session.delete(template)
        await session.commit()

    @staticmethod
    async def enhance(
        prompt: str, style: str, include_negative: bool
    ) -> dict:
        enhancer = PromptEnhancer()
        enhanced, negative = await enhancer.enhance(
            prompt, style=style, include_negative=include_negative
        )
        return {
            "enhanced_prompt": enhanced,
            "negative_prompt": negative,
            "method": "llm" if enhancer.llm.available else "rule_based",
        }


__all__ = ["PromptService"]
