"""API v1 router aggregation."""
from fastapi import APIRouter

from videoforge.api.v1 import (
    assets,
    auth,
    evaluation,
    generation_jobs,
    health,
    models,
    projects,
    prompts,
    scripts,
    users,
    videos,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(scripts.router, prefix="/scripts", tags=["scripts"])
api_router.include_router(prompts.router, prefix="/prompts", tags=["prompts"])
api_router.include_router(generation_jobs.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(videos.router, prefix="/videos", tags=["videos"])
api_router.include_router(models.router, prefix="/models", tags=["models"])
api_router.include_router(evaluation.router, prefix="/evaluations", tags=["evaluations"])
api_router.include_router(assets.router, prefix="/assets", tags=["assets"])
