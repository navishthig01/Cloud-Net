
"""add incident_id to anomalies

Revision ID: 45c72b4f0bea
Revises: d2a05c32faa0
Create Date: 2026-12-23 10:05:46.696001

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '45c72b4f0bea'
down_revision: Union[str, Sequence[str], None] = 'd2a05c32faa0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.add_column(
        'anomalies',
        sa.Column('incident_id', sa.Integer(), nullable=True)
    )

    op.create_index(
        'ix_anomalies_incident_id',
        'anomalies',
        ['incident_id'],
        unique=False
    )

    op.create_foreign_key(
        'fk_anomalies_incident_id_incidents',
        'anomalies',
        'incidents',
        ['incident_id'],
        ['id']
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_constraint(
        'fk_anomalies_incident_id_incidents',
        'anomalies',
        type_='foreignkey'
    )

    op.drop_index(
        'ix_anomalies_incident_id',
        table_name='anomalies'
    )

    op.drop_column('anomalies', 'incident_id')
