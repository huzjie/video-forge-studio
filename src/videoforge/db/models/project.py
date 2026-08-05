"""Creative project container model."""
from __future__ import annotations

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from videoforge.config.constants import PROJECT_STATUS_ACTIVE
from videoforge.db.base import Base, TimestampMixin


class Project(TimestampMixin, Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(32), default=PROJECT_STATUS_ACTIVE, nullable=False
    )
    settings_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    owner = relationship("User", backref="projects")
    scripts = relationship(
        "Script", back_populates="project", cascade="all, delete-orphan"
    )
    videos = relationship(
        "Video", back_populates="project", cascade="all, delete-orphan"
    )
    jobs = relationship(
        "GenerationJob", back_populates="project", cascade="all, delete-orphan"
    )
