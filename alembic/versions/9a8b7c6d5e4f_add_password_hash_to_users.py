"""add password hash to users

Revision ID: 9a8b7c6d5e4f
Revises: 40b3155ab84a
Create Date: 2026-05-08 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision: str = '9a8b7c6d5e4f'
down_revision: Union[str, None] = '40b3155ab84a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    column_names = {column['name'] for column in inspector.get_columns('api_users')}

    if 'password_hash' not in column_names:
        op.add_column('api_users', sa.Column('password_hash', sa.String(length=512), nullable=True))


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    column_names = {column['name'] for column in inspector.get_columns('api_users')}

    if 'password_hash' in column_names:
        op.drop_column('api_users', 'password_hash')