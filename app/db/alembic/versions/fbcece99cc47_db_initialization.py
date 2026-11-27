"""DB initialization

Revision ID: fbcece99cc47
Revises: e7fa953f6a7e
Create Date: 2026-11-27 23:37:56.373347

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fbcece99cc47'
down_revision = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table("users",
        sa.Column('id',sa.Integer,sa.Identity(start=10000),primary_key=True),
        sa.Column('username',sa.String(50),nullable=False,unique=True,index=True),
        sa.Column('password',sa.String(50),nullable=False),              
    )

    op.create_table("links",
        sa.Column('id',sa.Integer,sa.Identity(start=10000),primary_key=True),
        sa.Column('link',sa.String(2048),nullable=False),
        sa.Column('alias',sa.String(50),nullable=False,unique=True,index=True),
        sa.Column('userId',sa.Integer,sa.ForeignKey('users.id'),nullable=False)
    )


def downgrade() -> None:
    op.drop_table("users")
    op.drop_table("links")
