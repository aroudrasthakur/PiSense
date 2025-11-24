"""add meta column to conversation_logs

Revision ID: 0001_add_meta_column_to_conversation_logs
Revises: 
Create Date: 2025-11-23 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_add_meta_column_to_conversation_logs'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add a JSON column `meta` to conversation_logs
    op.add_column('conversation_logs', sa.Column('meta', sa.JSON(), nullable=True))


def downgrade() -> None:
    # Remove the `meta` column
    op.drop_column('conversation_logs', 'meta')
