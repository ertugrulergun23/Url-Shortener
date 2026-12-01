"""db_initialization

Revision ID: 27eb4f62c633
Revises: 
Create Date: 2026-12-01 22:57:01.389823

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '27eb4f62c633'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), sa.Identity(start=10000), primary_key=True),
        sa.Column("username", sa.String(50), nullable=False, unique=True, index=True),
        sa.Column("password", sa.String(255), nullable=False),
    )
    op.create_table(
        "links",
        sa.Column("id", sa.Integer(), sa.Identity(start=10000), primary_key=True),
        sa.Column("link", sa.String(2048), nullable=False),
        sa.Column("alias", sa.String(50), nullable=False, unique=True, index=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
    )
def downgrade() -> None:
    op.drop_table("links")
    op.drop_table("users")