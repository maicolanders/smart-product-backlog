"""estimation table for stage 3

Revision ID: e7a3c9d1f4b6
Revises: d5e2b8f0a3c4
Create Date: 2026-10-29 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'e7a3c9d1f4b6'
down_revision: Union[str, Sequence[str], None] = 'd5e2b8f0a3c4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_UNIQUE_STORY = 'uq_estimation_story_id'


def _stage3_columns() -> list[sa.Column]:
    return [
        sa.Column('questions', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('confidence', sa.String(length=10), nullable=True),
        sa.Column('story_points', sa.Integer(), nullable=True),
        sa.Column('needs_spike', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('adjusted_by_user', sa.Boolean(), server_default=sa.text('false'), nullable=False),
    ]


def upgrade() -> None:
    """Upgrade schema."""
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table('estimation'):
        op.create_table('estimation',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('story_id', sa.UUID(), nullable=False),
        sa.Column('effort', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('uncertainty', sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column('factors', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'::jsonb"), nullable=False),
        *_stage3_columns(),
        sa.ForeignKeyConstraint(['story_id'], ['user_story.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('story_id', name=_UNIQUE_STORY)
        )
        return

    # La BD creada desde database/schemas/schema.sql ya trae la tabla (en su
    # forma original o en la actual): solo se completa lo que le falte.
    existing = {column['name'] for column in inspector.get_columns('estimation')}
    for column in _stage3_columns():
        if column.name not in existing:
            op.add_column('estimation', column)
    op.execute("UPDATE estimation SET factors = '[]'::jsonb WHERE factors IS NULL")
    op.alter_column('estimation', 'factors', nullable=False, server_default=sa.text("'[]'::jsonb"))
    unique_names = {c['name'] for c in inspector.get_unique_constraints('estimation')}
    if _UNIQUE_STORY not in unique_names:
        op.create_unique_constraint(_UNIQUE_STORY, 'estimation', ['story_id'])


def downgrade() -> None:
    """Downgrade schema: vuelve a la forma original de schema.sql."""
    op.drop_constraint(_UNIQUE_STORY, 'estimation', type_='unique')
    op.alter_column('estimation', 'factors', nullable=True, server_default=None)
    for column in _stage3_columns():
        op.drop_column('estimation', column.name)
