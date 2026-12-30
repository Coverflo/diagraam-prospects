"""add prospects

Revision ID: prospects_0001
Revises:
Create Date: 2026-12-30 08:55:14.132726

"""
from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel.sql.sqltypes
from alembic import op


revision: str = 'prospects_0001'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = 'prospects'
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "prospects",
        sa.Column("name", sqlmodel.sql.sqltypes.AutoString(length=200), nullable=False),
        sa.Column("company", sqlmodel.sql.sqltypes.AutoString(length=200), nullable=False),
        sa.Column("email", sqlmodel.sql.sqltypes.AutoString(length=320), nullable=False),
        sa.Column("source_url", sqlmodel.sql.sqltypes.AutoString(length=2000), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.Enum("PENDING", "VALID", "REVIEW", name="prospectstatus"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_prospects_email", "prospects", ["email"], unique=True)
    op.create_index("ix_prospects_status", "prospects", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_prospects_status", table_name="prospects")
    op.drop_index("ix_prospects_email", table_name="prospects")
    op.drop_table("prospects")
