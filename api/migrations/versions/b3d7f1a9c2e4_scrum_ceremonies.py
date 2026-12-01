"""scrum: sprints, tablero, ceremonias y defectos

Revision ID: b3d7f1a9c2e4
Revises: a9c3e5f7b1d2
Create Date: 2026-11-23 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b3d7f1a9c2e4'
down_revision: Union[str, Sequence[str], None] = 'a9c3e5f7b1d2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    if sa.inspect(op.get_bind()).has_table('sprint'):
        return
    op.create_table('sprint',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('project_id', sa.UUID(), nullable=False),
    sa.Column('number', sa.Integer(), nullable=False),
    sa.Column('goal', sa.Text(), nullable=True),
    sa.Column('start_date', sa.Date(), nullable=False),
    sa.Column('end_date', sa.Date(), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('committed_points', sa.Integer(), server_default=sa.text('0'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['project_id'], ['project.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('project_id', 'number', name='uq_sprint_project_number')
    )
    op.create_index('ix_sprint_project_id', 'sprint', ['project_id'])

    op.create_table('sprint_item',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('sprint_id', sa.UUID(), nullable=False),
    sa.Column('story_id', sa.UUID(), nullable=False),
    sa.Column('story_points', sa.Integer(), server_default=sa.text('0'), nullable=False),
    sa.Column('board_status', sa.String(length=20), nullable=False),
    sa.Column('review_result', sa.String(length=20), nullable=True),
    sa.Column('carried_over', sa.Boolean(), server_default=sa.text('false'), nullable=False),
    sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('done_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['sprint_id'], ['sprint.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['story_id'], ['user_story.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('sprint_id', 'story_id', name='uq_sprint_item_story')
    )
    op.create_index('ix_sprint_item_sprint_id', 'sprint_item', ['sprint_id'])

    op.create_table('sprint_item_event',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('sprint_item_id', sa.UUID(), nullable=False),
    sa.Column('from_status', sa.String(length=20), nullable=False),
    sa.Column('to_status', sa.String(length=20), nullable=False),
    sa.Column('changed_by', sa.UUID(), nullable=True),
    sa.Column('changed_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['sprint_item_id'], ['sprint_item.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['changed_by'], ['user.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_sprint_item_event_sprint_item_id', 'sprint_item_event', ['sprint_item_id'])

    op.create_table('ceremony',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('sprint_id', sa.UUID(), nullable=False),
    sa.Column('type', sa.String(length=20), nullable=False),
    sa.Column('held_on', sa.Date(), nullable=False),
    sa.Column('notes', sa.Text(), nullable=True),
    sa.Column('created_by', sa.UUID(), nullable=True),
    sa.ForeignKeyConstraint(['sprint_id'], ['sprint.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['created_by'], ['user.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('sprint_id', 'type', 'held_on', name='uq_ceremony_sprint_type_day')
    )
    op.create_index('ix_ceremony_sprint_id', 'ceremony', ['sprint_id'])

    op.create_table('daily_entry',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('ceremony_id', sa.UUID(), nullable=False),
    sa.Column('user_id', sa.UUID(), nullable=False),
    sa.Column('yesterday', sa.Text(), nullable=True),
    sa.Column('today', sa.Text(), nullable=True),
    sa.Column('blockers', sa.Text(), nullable=True),
    sa.Column('mood', sa.Integer(), nullable=False),
    sa.CheckConstraint('mood BETWEEN 1 AND 5', name='chk_daily_entry_mood'),
    sa.ForeignKeyConstraint(['ceremony_id'], ['ceremony.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('ceremony_id', 'user_id', name='uq_daily_entry_user')
    )
    op.create_index('ix_daily_entry_ceremony_id', 'daily_entry', ['ceremony_id'])

    op.create_table('retro_item',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('ceremony_id', sa.UUID(), nullable=False),
    sa.Column('category', sa.String(length=20), nullable=False),
    sa.Column('text', sa.Text(), nullable=False),
    sa.Column('owner_id', sa.UUID(), nullable=True),
    sa.Column('done', sa.Boolean(), server_default=sa.text('false'), nullable=False),
    sa.ForeignKeyConstraint(['ceremony_id'], ['ceremony.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['owner_id'], ['user.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_retro_item_ceremony_id', 'retro_item', ['ceremony_id'])

    op.create_table('health_score',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('ceremony_id', sa.UUID(), nullable=False),
    sa.Column('user_id', sa.UUID(), nullable=False),
    sa.Column('dimension', sa.String(length=40), nullable=False),
    sa.Column('score', sa.Integer(), nullable=False),
    sa.CheckConstraint('score BETWEEN 1 AND 5', name='chk_health_score_range'),
    sa.ForeignKeyConstraint(['ceremony_id'], ['ceremony.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('ceremony_id', 'user_id', 'dimension', name='uq_health_score')
    )
    op.create_index('ix_health_score_ceremony_id', 'health_score', ['ceremony_id'])

    op.create_table('defect',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('sprint_id', sa.UUID(), nullable=False),
    sa.Column('story_id', sa.UUID(), nullable=True),
    sa.Column('title', sa.Text(), nullable=False),
    sa.Column('severity', sa.String(length=10), nullable=False),
    sa.Column('escaped', sa.Boolean(), server_default=sa.text('false'), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['sprint_id'], ['sprint.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['story_id'], ['user_story.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_defect_sprint_id', 'defect', ['sprint_id'])


def downgrade() -> None:
    """Downgrade schema."""
    for table in (
        'defect', 'health_score', 'retro_item', 'daily_entry',
        'ceremony', 'sprint_item_event', 'sprint_item', 'sprint',
    ):
        op.drop_table(table)
