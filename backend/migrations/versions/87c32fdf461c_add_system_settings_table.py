
"""add system settings table

Revision ID: 87c32fdf461c
Revises: 45c72b4f0bea
Create Date: 2026-12-24 21:28:20.000221
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "87c32fdf461c"
down_revision: Union[str, Sequence[str], None] = "45c72b4f0bea"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create system settings table."""

    op.create_table(
        "system_settings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "notifications_enabled",
            sa.Boolean(),
            nullable=False,
        ),
        sa.Column(
            "auto_healing_enabled",
            sa.Boolean(),
            nullable=False,
        ),
        sa.Column(
            "health_checks_enabled",
            sa.Boolean(),
            nullable=False,
        ),
        sa.Column(
            "max_recovery_attempts",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "cooldown_seconds",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_system_settings_id",
        "system_settings",
        ["id"],
        unique=False,
    )


def downgrade() -> None:
    """Remove system settings table."""

    op.drop_index(
        "ix_system_settings_id",
        table_name="system_settings",
    )

    op.drop_table("system_settings")
