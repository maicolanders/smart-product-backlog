"""prioritization table for stage 4

Revision ID: f1b4d8e2a6c9
Revises: e7a3c9d1f4b6
Create Date: 2026-10-29 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'f1b4d8e2a6c9'
down_revision: Union[str, Sequence[str], None] = 'e7a3c9d1f4b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_UNIQUE_STORY = 'uq_prioritization_story_id'


def _stage4_columns() -> list[sa.Column]:
    return [
        sa.Column('factors', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('moscow', sa.String(length=10), nullable=True),
        sa.Column('moscow_justification', sa.Text(), nullable=True),
        sa.Column('questions', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'::jsonb"), nullable=False),
        sa.Column('confidence', sa.String(length=10), nullable=True),
        sa.Column('adjusted_by_user', sa.Boolean(), server_default=sa.text('false'), nullable=False),
    ]


def upgrade() -> None:
    """Upgrade schema."""
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table('prioritization'):
        op.create_table('prioritization',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('story_id', sa.UUID(), nullable=False),
        sa.Column('method', sa.String(length=50), nullable=False),
        sa.Column('score', sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column('priority', sa.Integer(), nullable=True),
        *_stage4_columns(),
        sa.ForeignKeyConstraint(['story_id'], ['user_story.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('story_id', name=_UNIQUE_STORY)
        )
        return

    # La BD creada desde database/schemas/schema.sql ya trae la tabla (en su
    # forma original o en la actual): solo se completa lo que le falte.
    existing = {column['name'] for column in inspector.get_columns('prioritization')}
    for column in _stage4_columns():
        if column.name not in existing:
            op.add_column('prioritization', column)
    unique_names = {c['name'] for c in inspector.get_unique_constraints('prioritization')}
    if _UNIQUE_STORY not in unique_names:
        op.create_unique_constraint(_UNIQUE_STORY, 'prioritization', ['story_id'])


def downgrade() -> None:
    """Downgrade schema: vuelve a la forma original de schema.sql."""
    op.drop_constraint(_UNIQUE_STORY, 'prioritization', type_='unique')
    for column in _stage4_columns():
        op.drop_column('prioritization', column.name)
