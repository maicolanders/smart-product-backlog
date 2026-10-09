"""user_story acceptance criteria

Revision ID: d5e2b8f0a3c4
Revises: c4d1a7e9f2b3
Create Date: 2026-10-07 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'd5e2b8f0a3c4'
down_revision: Union[str, Sequence[str], None] = 'c4d1a7e9f2b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'user_story',
        sa.Column(
            'acceptance_criteria',
            postgresql.ARRAY(sa.Text()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('user_story', 'acceptance_criteria')
