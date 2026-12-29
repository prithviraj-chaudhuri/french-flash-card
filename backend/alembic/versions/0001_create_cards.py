"""Create the cards table and seed it from the mock data.

Revision ID: 0001
Revises:
"""

import json
from pathlib import Path

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

SEED_PATH = Path(__file__).resolve().parents[2] / "app" / "data" / "cards.json"


def upgrade() -> None:
    cards = op.create_table(
        "cards",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("english", sa.Text(), nullable=False),
        sa.Column("french", sa.Text(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("difficulty", sa.String(100), nullable=True),
        sa.Column("notion_page_id", sa.String(36), nullable=True, unique=True),
        sa.Column("last_edited_time", sa.DateTime(timezone=True), nullable=True),
    )
    seed = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    # Ids are left to the database so the Postgres sequence stays in step.
    op.bulk_insert(
        cards,
        [
            {"english": item["english"], "french": item["french"], "notes": item.get("notes")}
            for item in seed
        ],
    )


def downgrade() -> None:
    op.drop_table("cards")
