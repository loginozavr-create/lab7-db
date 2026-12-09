"""add category column to products

Revision ID: 002_add_category
Revises: 001_initial
Create Date: 2026-12-09 12:15:00.000000
"""

from alembic import op
import sqlalchemy as sa

revision = "002_add_category"
down_revision = "001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "products",
        sa.Column("category", sa.String(length=50), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("products", "category")