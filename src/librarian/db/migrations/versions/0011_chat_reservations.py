"""chat reservations: holds on the day's chat spend (expand-only: one new table, nothing else touched)

Revision ID: 0011
Revises: 0010
"""

import sqlalchemy as sa
from alembic import op

revision = "0011"
down_revision = "0010"


def upgrade() -> None:
    op.create_table(
        "chat_reservations",
        sa.Column("request_id", sa.String(64), primary_key=True),
        sa.Column("user_key", sa.String(64), nullable=False),
        sa.Column("day", sa.Date, nullable=False),
        sa.Column("usd", sa.Float, nullable=False),
        sa.Column("state", sa.String(16), nullable=False, server_default="held"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("chat_reservations_state_created", "chat_reservations", ["state", "created_at"])


def downgrade() -> None:
    op.drop_index("chat_reservations_state_created", table_name="chat_reservations")
    op.drop_table("chat_reservations")
