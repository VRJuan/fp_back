"""create registration requests table

Revision ID: 3c2b1a9d8e7f
Revises: 9a8b7c6d5e4f
Create Date: 2026-05-08 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3c2b1a9d8e7f'
down_revision: Union[str, None] = '9a8b7c6d5e4f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'api_registration_requests',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('uuid', sa.String(length=36), nullable=True),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('verification_code', sa.String(length=255), nullable=True),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('principal_name', sa.String(length=255), nullable=True),
        sa.Column('is_verified', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_api_registration_requests_uuid'), 'api_registration_requests', ['uuid'], unique=True)
    op.create_index(op.f('ix_api_registration_requests_email'), 'api_registration_requests', ['email'], unique=True)
    op.create_index(op.f('ix_api_registration_requests_verification_code'), 'api_registration_requests', ['verification_code'], unique=False)
    op.create_index(op.f('ix_api_registration_requests_principal_name'), 'api_registration_requests', ['principal_name'], unique=True)


def downgrade() -> None:
    op.drop_index(op.f('ix_api_registration_requests_principal_name'), table_name='api_registration_requests')
    op.drop_index(op.f('ix_api_registration_requests_verification_code'), table_name='api_registration_requests')
    op.drop_index(op.f('ix_api_registration_requests_email'), table_name='api_registration_requests')
    op.drop_index(op.f('ix_api_registration_requests_uuid'), table_name='api_registration_requests')
    op.drop_table('api_registration_requests')
