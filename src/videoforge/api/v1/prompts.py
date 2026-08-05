"""Prompt template & enhancement endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from videoforge.api.deps import CurrentUser, DbSession
from videoforge.api.errors import not_found
from videoforge.schemas.common import Message
from videoforge.schemas.prompt import (
    PromptEnhanceRequest,
    PromptEnhanceResponse,
    PromptTemplateCreate,
    PromptTemplateRead,
    PromptTemplateUpdate,
)
from videoforge.services.prompt_service import PromptService

router = APIRouter()


@router.get("/templates", response_model=list[PromptTemplateRead])
async def list_templates(
    current_user: CurrentUser,
    session: DbSession,
    category: str | None = None,
) -> list[PromptTemplateRead]:
    templates = await PromptService.list_templates(session, category)
    return [PromptTemplateRead.model_validate(t) for t in templates]


@router.post(
    "/templates", response_model=PromptTemplateRead, status_code=status.HTTP_201_CREATED
)
async def create_template(
    data: PromptTemplateCreate,
    current_user: CurrentUser,
    session: DbSession,
) -> PromptTemplateRead:
    try:
        template = await PromptService.create_template(session, data)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return PromptTemplateRead.model_validate(template)


@router.put("/templates/{template_id}", response_model=PromptTemplateRead)
async def update_template(
    template_id: int,
    data: PromptTemplateUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> PromptTemplateRead:
    from videoforge.db.models.prompt_template import PromptTemplate

    template = await session.get(PromptTemplate, template_id)
    if template is None:
        raise not_found("Template not found")
    updated = await PromptService.update_template(session, template, data)
    return PromptTemplateRead.model_validate(updated)


@router.delete("/templates/{template_id}", response_model=Message)
async def delete_template(
    template_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> Message:
    from videoforge.db.models.prompt_template import PromptTemplate

    template = await session.get(PromptTemplate, template_id)
    if template is None:
        raise not_found("Template not found")
    try:
        await PromptService.delete_template(session, template)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return Message(detail="Template deleted")


@router.post("/enhance", response_model=PromptEnhanceResponse)
async def enhance_prompt(
    data: PromptEnhanceRequest,
    current_user: CurrentUser,
) -> PromptEnhanceResponse:
    result = await PromptService.enhance(
        data.prompt, style=data.style, include_negative=data.negative_prompt
    )
    return PromptEnhanceResponse(**result)
