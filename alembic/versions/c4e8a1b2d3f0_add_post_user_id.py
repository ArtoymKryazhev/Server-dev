"""Add post user_id

Revision ID: c4e8a1b2d3f0
Revises: 69a3d8f546d0
Create Date: 2026-12-13 16:22:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c4e8a1b2d3f0'
down_revision: Union[str, Sequence[str], None] = '69a3d8f546d0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        'post',
        sa.Column('user_id', sa.Integer(), nullable=True, comment='ID пользователя'),
        schema='post',
    )
    op.execute(
        """
        UPDATE post.post
        SET user_id = (SELECT id FROM users."user" ORDER BY id LIMIT 1)
        WHERE user_id IS NULL
          AND EXISTS (SELECT 1 FROM users."user")
        """
    )
    op.alter_column('post', 'user_id', existing_type=sa.Integer(), nullable=False, schema='post')
    op.create_foreign_key(
        'fk_post_user_id',
        'post',
        'user',
        ['user_id'],
        ['id'],
        source_schema='post',
        referent_schema='users',
        ondelete='CASCADE',
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('fk_post_user_id', 'post', schema='post', type_='foreignkey')
    op.drop_column('post', 'user_id', schema='post')
