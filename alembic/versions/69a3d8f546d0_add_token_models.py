"""Add token models

Revision ID: 69a3d8f546d0
Revises: 69722f3ee65e
Create Date: 2026-11-27 12:26:20.009436

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '69a3d8f546d0'
down_revision: Union[str, Sequence[str], None] = '69722f3ee65e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'refresh_token',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='Идентификатор'),
        sa.Column('user_id', sa.Integer(), nullable=False, comment='ID пользователя'),
        sa.Column('expire_at', sa.DateTime(), nullable=False, comment='Дата истечения refresh-токена'),
        sa.Column('created_at', sa.DateTime(), nullable=False, comment='Дата создания refresh-токена'),
        sa.ForeignKeyConstraint(['user_id'], ['users.user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='users',
    )
    with op.batch_alter_table('refresh_token', schema='users') as batch_op:
        batch_op.create_index(batch_op.f('ix_users_refresh_token_id'), ['id'], unique=True)

    op.create_table(
        'access_token',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='Идентификатор'),
        sa.Column('user_id', sa.Integer(), nullable=False, comment='ID пользователя'),
        sa.Column(
            'expire_at',
            sa.DateTime(),
            nullable=False,
            comment='Срок действия access-токена',
        ),
        sa.Column(
            'created_at',
            sa.DateTime(),
            server_default=sa.text('now()'),
            nullable=False,
            comment='Дата создания access-токена',
        ),
        sa.Column('refresh_id', sa.Integer(), nullable=False, comment='ID refresh-токена'),
        sa.ForeignKeyConstraint(['refresh_id'], ['users.refresh_token.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        schema='users',
    )
    with op.batch_alter_table('access_token', schema='users') as batch_op:
        batch_op.create_index(batch_op.f('ix_users_access_token_id'), ['id'], unique=True)

    with op.batch_alter_table('user', schema='users') as batch_op:
        batch_op.add_column(sa.Column('last_login_at', sa.TIMESTAMP(), nullable=True, comment='Последний вход'))


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('user', schema='users') as batch_op:
        batch_op.drop_column('last_login_at')

    with op.batch_alter_table('access_token', schema='users') as batch_op:
        batch_op.drop_index(batch_op.f('ix_users_access_token_id'))

    op.drop_table('access_token', schema='users')
    with op.batch_alter_table('refresh_token', schema='users') as batch_op:
        batch_op.drop_index(batch_op.f('ix_users_refresh_token_id'))

    op.drop_table('refresh_token', schema='users')
