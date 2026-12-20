"""rename filename to file_name

Revision ID: d88cf4908a5e
Revises: 26234674018e
Create Date: 2026-12-20 19:19:45.217510

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd88cf4908a5e'
down_revision: Union[str, Sequence[str], None] = '26234674018e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "documents",
        "filename",
        new_column_name="file_name",
        existing_type=sa.String(length=255),
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "documents",
        "file_name",
        new_column_name="filename",
        existing_type=sa.String(length=255),
        existing_nullable=False,
    )
