"""add enhanced indexes

Revision ID: 0002
Revises: 0001
Create Date: 2026-08-05

"""
from __future__ import annotations

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index("ix_evaluations_created", "evaluations", ["created_at"])
    op.create_index("ix_videos_created", "videos", ["created_at"])
    op.create_index("ix_scripts_created", "scripts", ["created_at"])
    op.create_index("ix_assets_user", "assets", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_assets_user", table_name="assets")
    op.drop_index("ix_scripts_created", table_name="scripts")
    op.drop_index("ix_videos_created", table_name="videos")
    op.drop_index("ix_evaluations_created", table_name="evaluations")
