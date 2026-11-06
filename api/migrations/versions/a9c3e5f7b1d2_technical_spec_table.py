"""technical spec table (especificación técnica por épica)

Revision ID: a9c3e5f7b1d2
Revises: f1b4d8e2a6c9
Create Date: 2026-11-05 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'a9c3e5f7b1d2'
down_revision: Union[str, Sequence[str], None] = 'f1b4d8e2a6c9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    if sa.inspect(op.get_bind()).has_table('technical_spec'):
        return
    op.create_table('technical_spec',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('project_id', sa.UUID(), nullable=False),
    sa.Column('epic_id', sa.UUID(), nullable=False),
    sa.Column('content', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
    sa.Column('generated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['project_id'], ['project.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['epic_id'], ['epic.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('epic_id', name='uq_technical_spec_epic_id')
    )
    op.create_index('idx_technical_spec_project', 'technical_spec', ['project_id'])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('idx_technical_spec_project', table_name='technical_spec')
    op.drop_table('technical_spec')
