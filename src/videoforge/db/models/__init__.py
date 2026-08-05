"""ORM models package - import all models so metadata is complete."""
from videoforge.db.models.asset import Asset
from videoforge.db.models.evaluation import Evaluation
from videoforge.db.models.generation_job import GenerationJob
from videoforge.db.models.model_registry import ModelRegistry
from videoforge.db.models.project import Project
from videoforge.db.models.prompt_template import PromptTemplate
from videoforge.db.models.script import Script
from videoforge.db.models.user import User
from videoforge.db.models.video import Video

__all__ = [
    "User",
    "Project",
    "Script",
    "PromptTemplate",
    "GenerationJob",
    "Video",
    "Evaluation",
    "ModelRegistry",
    "Asset",
]
