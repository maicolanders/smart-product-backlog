"""user_story agent assignee for IA stories

Revision ID: c4d1a7e9f2b3
Revises: bb26bde752eb
Create Date: 2026-10-07 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c4d1a7e9f2b3'
down_revision: Union[str, Sequence[str], None] = 'bb26bde752eb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CONSTRAINT = 'chk_user_story_assignee_by_stage2'


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('user_story', sa.Column('agent_config_id', sa.UUID(), nullable=True))
    op.create_foreign_key(
        'fk_user_story_agent_config', 'user_story', 'agent_config',
        ['agent_config_id'], ['id'], ondelete='SET NULL',
    )
    op.drop_constraint(CONSTRAINT, 'user_story', type_='check')
    op.create_check_constraint(
        CONSTRAINT, 'user_story',
        "status = 'draft' OR assignee_id IS NOT NULL OR agent_config_id IS NOT NULL",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(CONSTRAINT, 'user_story', type_='check')
    op.create_check_constraint(
        CONSTRAINT, 'user_story', "status = 'draft' OR assignee_id IS NOT NULL"
    )
    op.drop_constraint('fk_user_story_agent_config', 'user_story', type_='foreignkey')
    op.drop_column('user_story', 'agent_config_id')
