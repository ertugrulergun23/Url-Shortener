"""db_initialization

Revision ID: d41025e748f4
Revises:
Create Date: 2026-12-01 22:59:19.961681

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd41025e748f4'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=False),
        sa.Column("username", sa.String(50), nullable=False, unique=True, index=True),
        sa.Column("password", sa.String(255), nullable=False),
    )
    op.create_table(
        "analytics",
        sa.Column("id", sa.Integer(), sa.Identity(start=1), primary_key=True),
        sa.Column("link", sa.String(2048), nullable=False),
        sa.Column("alias", sa.String(50), nullable=False, unique=True, index=True),
        sa.Column("count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
    )
def downgrade() -> None:
    op.drop_table("analytics")
    op.drop_table("users")