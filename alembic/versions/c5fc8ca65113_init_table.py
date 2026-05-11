"""init table

Revision ID: c5fc8ca65113
Revises:
Create Date: 2026-05-09 18:21:40.154293

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'c5fc8ca65113'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        "audit_logs",

        sa.Column(
            "id",
            sa.UUID,
            primary_key=True,
            nullable=False
        ),

        sa.Column(
            "service_name",
            sa.Text(),
            nullable=False
        ),

        sa.Column(
            "module",
            sa.Text(),
            nullable=False
        ),

        sa.Column(
            "action",
            sa.Text(),
            nullable=False
        ),

        sa.Column(
            "description",
            sa.Text(),
            nullable=False
        ),

        sa.Column(
            "created_by",
            sa.Text(),
            nullable=False
        ),

        sa.Column(
            "metadata",
            postgresql.JSONB,            
            nullable=True
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False
        )
    )

    op.create_table(
        "application_logs",

        sa.Column(
            "id",
            sa.UUID,
            primary_key=True,
            nullable=False
        ),

        sa.Column(
            "service_name",
            sa.Text(),
            nullable=False
        ),

        sa.Column(
            "level",
            sa.Text(),
            nullable=False
        ),

        sa.Column(
            "message",
            sa.Text(),
            nullable=False
        ),

        sa.Column(
            "endpoint",
            sa.Text(),
            nullable=True
        ),

        sa.Column(
            "method",
            sa.Text(),
            nullable=True
        ),

        sa.Column(
            "metadata",
            postgresql.JSONB,
            nullable=True
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False
        )
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_table("application_logs")
    op.drop_table("audit_logs")