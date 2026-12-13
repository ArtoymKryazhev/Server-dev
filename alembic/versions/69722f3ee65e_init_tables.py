"""init tables

Revision ID: 69722f3ee65e
Revises:
Create Date: 2026-11-27 12:18:44.139259

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '69722f3ee65e'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute('CREATE SCHEMA IF NOT EXISTS users')
    op.execute('CREATE SCHEMA IF NOT EXISTS post')
    op.create_table(
        'post',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='Идентификатор'),
        sa.Column('name', sa.String(length=255), nullable=False, comment='Название поста'),
        sa.Column('content', sa.Text(), nullable=False, comment='Контент'),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('NOW()'), nullable=False, comment='Создан'),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False, comment='Удалено'),
        sa.Column('deleted_by', sa.Integer(), server_default=sa.text('NULL'), nullable=True, comment='Удалил'),
        sa.Column(
            'deleted_at',
            sa.TIMESTAMP(),
            server_default=sa.text('NULL'),
            nullable=True,
            comment='Время удаления',
        ),
        sa.PrimaryKeyConstraint('id'),
        schema='post',
    )
    with op.batch_alter_table('post', schema='post') as batch_op:
        batch_op.create_index(batch_op.f('ix_post_post_id'), ['id'], unique=True)

    op.create_table(
        'user',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False, comment='Идентификатор'),
        sa.Column('username', sa.String(length=50), nullable=False, comment='Никнейм пользователя'),
        sa.Column('email', sa.String(length=120), nullable=False, comment='Почта'),
        sa.Column('login', sa.String(length=255), nullable=False, comment='Логин'),
        sa.Column('password', sa.String(length=255), nullable=False, comment='Пароль'),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False, comment='Удалено'),
        sa.Column('deleted_by', sa.Integer(), server_default=sa.text('NULL'), nullable=True, comment='Удалил'),
        sa.Column(
            'deleted_at',
            sa.TIMESTAMP(),
            server_default=sa.text('NULL'),
            nullable=True,
            comment='Время удаления',
        ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('login'),
        sa.UniqueConstraint('username'),
        schema='users',
    )
    with op.batch_alter_table('user', schema='users') as batch_op:
        batch_op.create_index(batch_op.f('ix_users_user_id'), ['id'], unique=True)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('user', schema='users') as batch_op:
        batch_op.drop_index(batch_op.f('ix_users_user_id'))

    op.drop_table('user', schema='users')
    with op.batch_alter_table('post', schema='post') as batch_op:
        batch_op.drop_index(batch_op.f('ix_post_post_id'))

    op.drop_table('post', schema='post')
    op.execute('DROP SCHEMA IF EXISTS post')
    op.execute('DROP SCHEMA IF EXISTS users')
