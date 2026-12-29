"""Copy cards from a Notion database into the cards table."""

import logging
import threading
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from typing import Any

from notion_client import Client
from notion_client.helpers import iterate_paginated_api
from sqlalchemy import Engine, delete, func, or_, select
from sqlalchemy.orm import Session

from app.models.card import Card
from app.models.notion_card import NotionCard

logger = logging.getLogger(__name__)

# Notion rounds edit times to the minute and indexes changes with a delay,
# so each incremental run re-reads a little of the previous window.
OVERLAP = timedelta(minutes=10)

# Stops the startup, incremental and daily jobs from writing at the same time.
_sync_lock = threading.Lock()


def _plain_text(prop: dict[str, Any] | None) -> str:
    """Join the segments of a title or rich text property."""
    if not prop:
        return ""
    segments = prop.get(prop.get("type", "")) or []
    return "".join(segment["plain_text"] for segment in segments).strip()


def parse_page(page: dict[str, Any]) -> NotionCard | None:
    """Return ``None`` for a page without both French and English text."""
    properties = page["properties"]
    french = _plain_text(properties.get("French"))
    english = _plain_text(properties.get("English"))
    if not french or not english:
        return None
    select_value = (properties.get("Difficulty") or {}).get("select")
    return NotionCard(
        notion_page_id=page["id"],
        english=english,
        french=french,
        notes=_plain_text(properties.get("Notes")) or None,
        difficulty=select_value["name"] if select_value else None,
        last_edited_time=datetime.fromisoformat(page["last_edited_time"]),
    )


def fetch_cards(
    client: Client, database_id: str, edited_since: datetime | None = None
) -> list[NotionCard]:
    """Read every matching page, raising rather than returning a partial result."""
    query: dict[str, Any] = {"page_size": 100, "result_type": "page"}
    if edited_since:
        query["filter"] = {
            "timestamp": "last_edited_time",
            "last_edited_time": {"on_or_after": edited_since.isoformat()},
        }

    def query_data_source(**kwargs: Any) -> Any:
        response: Any = client.data_sources.query(**kwargs)
        if (response.get("request_status") or {}).get("type") == "incomplete":
            raise RuntimeError("Notion returned an incomplete result")
        return response

    database: Any = client.databases.retrieve(database_id)
    cards: list[NotionCard] = []
    skipped = 0
    for data_source in database["data_sources"]:
        pages = iterate_paginated_api(query_data_source, data_source_id=data_source["id"], **query)
        for page in pages:
            if card := parse_page(page):
                cards.append(card)
            else:
                skipped += 1
    if skipped:
        logger.warning("Skipped %d Notion pages without French and English text", skipped)
    return cards


def _upsert(session: Session, cards: list[NotionCard]) -> None:
    ids = [card.notion_page_id for card in cards]
    existing = {
        row.notion_page_id: row
        for row in session.scalars(select(Card).where(Card.notion_page_id.in_(ids)))
    }
    for card in cards:
        row = existing.get(card.notion_page_id)
        if row is None:
            # Remembered in case pagination returns the same page twice.
            existing[card.notion_page_id] = row = Card(**asdict(card))
            session.add(row)
        else:
            for name, value in asdict(card).items():
                setattr(row, name, value)


def sync_new(engine: Engine, client: Client, database_id: str) -> None:
    """Add or update the cards edited in Notion since the last sync. Never deletes."""
    with _sync_lock:
        with Session(engine) as session:
            latest = session.scalar(select(func.max(Card.last_edited_time)))
        if latest and latest.tzinfo is None:  # SQLite drops the time zone
            latest = latest.replace(tzinfo=UTC)

        cards = fetch_cards(client, database_id, latest - OVERLAP if latest else None)

        with Session(engine) as session, session.begin():
            _upsert(session, cards)
        logger.info("Incremental Notion sync: %d cards added or updated", len(cards))


def sync_full(engine: Engine, client: Client, database_id: str) -> None:
    """Make the cards table mirror the Notion database, keeping ids of existing cards."""
    with _sync_lock:
        cards = fetch_cards(client, database_id)
        if not cards:
            # More likely a wrong database or renamed columns than an intentional wipe.
            logger.warning("No usable cards in Notion; leaving the table unchanged")
            return

        with Session(engine) as session, session.begin():
            ids = [card.notion_page_id for card in cards]
            session.execute(
                delete(Card).where(
                    or_(Card.notion_page_id.is_(None), Card.notion_page_id.not_in(ids))
                )
            )
            _upsert(session, cards)
        logger.info("Full Notion sync: table now holds %d cards", len(cards))
