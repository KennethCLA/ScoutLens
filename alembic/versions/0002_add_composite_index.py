"""add composite index on player_match_stats

Revision ID: 0002
Revises: 0001
Create Date: 2026-03-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_player_match_stats_player_match",
        "player_match_stats",
        ["player_id", "match_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_player_match_stats_player_match",
        table_name="player_match_stats",
    )
