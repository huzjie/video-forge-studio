"""Asset (upload) endpoints."""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import APIRouter, File, Form, UploadFile, status

from videoforge.api.deps import CurrentUser, DbSession
from videoforge.api.errors import not_found
from videoforge.schemas.asset import AssetRead, AssetUploadResponse
from videoforge.schemas.common import Message
from videoforge.services.project_service import ProjectService
from videoforge.services.storage_service import StorageService
from videoforge.utils.validators import validate_filename

router = APIRouter()
storage = StorageService()


@router.post("", response_model=AssetUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_asset(
    project_id: int = Form(...),
    kind: str = Form("image"),
    file: UploadFile = File(...),
    current_user: CurrentUser = None,
    session: DbSession = None,
) -> AssetUploadResponse:
    from videoforge.db.models.asset import Asset
    from datetime import datetime, timezone

    if current_user is None or session is None:
        raise not_found("Auth required")

    project = await ProjectService.get_owned(session, project_id, current_user.id)
    if project is None:
        raise not_found("Project not found")

    filename = validate_filename(file.filename or "upload.bin")
    content = await file.read()
    max_bytes = storage.settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        from videoforge.api.errors import bad_request

        raise bad_request(f"File exceeds max size {storage.settings.max_upload_mb}MB")

    storage_path = storage.save_upload(filename, content, subdir=f"project_{project_id}")
    asset = Asset(
        project_id=project_id,
        user_id=current_user.id,
        filename=filename,
        content_type=file.content_type,
        size_bytes=len(content),
        storage_path=str(storage_path),
        kind=kind,
        created_at=datetime.now(timezone.utc),
    )
    session.add(asset)
    await session.commit()
    await session.refresh(asset)

    return AssetUploadResponse(
        id=asset.id,
        filename=asset.filename,
        url=storage.public_url(asset.storage_path),
    )


@router.get("", response_model=list[AssetRead])
async def list_assets(
    project_id: int,
    current_user: CurrentUser,
    session: DbSession,
    kind: str | None = None,
) -> list[AssetRead]:
    from sqlalchemy import select

    from videoforge.db.models.asset import Asset

    project = await ProjectService.get_owned(session, project_id, current_user.id)
    if project is None:
        raise not_found("Project not found")
    stmt = (
        select(Asset)
        .where(Asset.project_id == project_id)
        .order_by(Asset.id.desc())
    )
    if kind:
        stmt = stmt.where(Asset.kind == kind)
    result = await session.execute(stmt)
    return [AssetRead.model_validate(a) for a in result.scalars().all()]


@router.delete("/{asset_id}", response_model=Message)
async def delete_asset(
    asset_id: int,
    project_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> Message:
    from videoforge.db.models.asset import Asset

    project = await ProjectService.get_owned(session, project_id, current_user.id)
    if project is None:
        raise not_found("Project not found")
    asset = await session.get(Asset, asset_id)
    if asset is None or asset.project_id != project_id:
        raise not_found("Asset not found")
    if asset.storage_path:
        path = Path(asset.storage_path)
        if path.exists():
            os.unlink(path)
    await session.delete(asset)
    await session.commit()
    return Message(detail="Asset deleted")
