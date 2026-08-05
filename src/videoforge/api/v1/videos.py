"""Video endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import FileResponse, Response

from videoforge.api.deps import CurrentUser, DbSession, PageParams
from videoforge.api.errors import not_found
from videoforge.schemas.common import Message, Page
from videoforge.schemas.video import VideoRead, VideoUpdate
from videoforge.services.video_service import VideoService

router = APIRouter()


@router.get("", response_model=Page[VideoRead])
async def list_videos(
    current_user: CurrentUser,
    session: DbSession,
    params: PageParams,
    engine: str | None = None,
    project_id: int | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
) -> Page[VideoRead]:
    page, page_size = params
    videos = await VideoService.list_for_user(
        session,
        current_user.id,
        engine=engine,
        project_id=project_id,
        status=status_filter,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    items = [VideoService.to_read(v) for v in videos]
    total = len(items)
    return Page(items=items, total=total, page=page, page_size=page_size, pages=max(1, -(-total // page_size)) if total else 0)


@router.get("/{video_id}", response_model=VideoRead)
async def get_video(
    video_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> VideoRead:
    video = await VideoService.get_owned(session, video_id, current_user.id)
    if video is None:
        raise not_found("Video not found")
    return VideoService.to_read(video)


@router.put("/{video_id}", response_model=VideoRead)
async def update_video(
    video_id: int,
    data: VideoUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> VideoRead:
    video = await VideoService.get_owned(session, video_id, current_user.id)
    if video is None:
        raise not_found("Video not found")
    updated = await VideoService.update(session, video, data)
    return VideoService.to_read(updated)


@router.delete("/{video_id}", response_model=Message)
async def delete_video(
    video_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> Message:
    video = await VideoService.get_owned(session, video_id, current_user.id)
    if video is None:
        raise not_found("Video not found")
    if video.file_path:
        try:
            import os

            os.unlink(video.file_path)
        except OSError:
            pass
    await session.delete(video)
    await session.commit()
    return Message(detail="Video deleted")


@router.get("/{video_id}/file")
async def download_video(
    video_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> Response:
    """Stream the generated video file (local engines only)."""
    video = await VideoService.get_owned(session, video_id, current_user.id)
    if video is None:
        raise not_found("Video not found")
    if video.file_path and __import__("os").path.exists(video.file_path):
        return FileResponse(
            video.file_path,
            media_type="video/mp4",
            filename=f"videoforge_{video_id}.mp4",
        )
    if video.url:
        raise HTTPException(
            status_code=status.HTTP_302_FOUND,
            detail="Remote video; use url field directly",
            headers={"Location": video.url},
        )
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video file unavailable")
