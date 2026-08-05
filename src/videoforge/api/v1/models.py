"""Model registry endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from videoforge.api.deps import CurrentAdmin, CurrentUser, DbSession
from videoforge.schemas.model import (
    EngineHealth,
    ModelInfo,
    ModelRegistryCreate,
    ModelRegistryRead,
)
from videoforge.services.model_service import ModelService

router = APIRouter()
service = ModelService()


@router.get("", response_model=list[ModelInfo])
async def list_models(current_user: CurrentUser) -> list[ModelInfo]:
    """List all registered engines with capabilities."""
    models = service.list_models()
    return [
        ModelInfo(
            engine=m["engine"],
            name=m["name"],
            description=m.get("capabilities", {}).get("description", ""),
            capabilities=m["capabilities"],
            enabled=m["configured"],
            configured=m["configured"],
        )
        for m in models
    ]


@router.get("/enabled", response_model=list[ModelInfo])
async def list_enabled(current_user: CurrentUser) -> list[ModelInfo]:
    models = service.list_enabled()
    return [
        ModelInfo(
            engine=m["engine"],
            name=m["name"],
            description="",
            capabilities=m["capabilities"],
            enabled=True,
            configured=m["configured"],
        )
        for m in models
    ]


@router.get("/health", response_model=list[EngineHealth])
async def engine_health(current_user: CurrentUser) -> list[EngineHealth]:
    return await service.health()


@router.post("", response_model=ModelRegistryRead, status_code=status.HTTP_201_CREATED)
async def register_model(
    data: ModelRegistryCreate,
    session: DbSession,
    _: CurrentAdmin,
) -> ModelRegistryRead:
    try:
        entry = await service.db_create(session, data)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return ModelRegistryRead.model_validate(entry)


@router.get("/db", response_model=list[ModelRegistryRead])
async def list_db_models(
    session: DbSession,
    _: CurrentAdmin,
) -> list[ModelRegistryRead]:
    entries = await service.db_list(session)
    return [ModelRegistryRead.model_validate(e) for e in entries]
