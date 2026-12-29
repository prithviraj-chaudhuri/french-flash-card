import json
import logging
import random
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.card import Card
from app.schemas.card import CardRead, DeckRead

logger = logging.getLogger(__name__)

MOCK_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "cards.json"


def load_mock_cards() -> list[CardRead]:
    data = json.loads(MOCK_DATA_PATH.read_text(encoding="utf-8"))
    return [CardRead.model_validate(item) for item in data]


def build_deck(session: Session | None, previous_id: int | None = None) -> DeckRead:
    """Return every card exactly once, in random order.

    ``previous_id`` is the last card of the finished deck; it is never dealt first,
    so no card shows twice in a row across a reshuffle.

    The mock JSON is used when no database is configured, reachable or populated.
    """
    cards: list[CardRead] = []
    if session is not None:
        try:
            rows = session.scalars(select(Card)).all()
            cards = [CardRead.model_validate(row) for row in rows]
        except SQLAlchemyError:
            logger.warning("Database unavailable, using mock data", exc_info=True)

    source = "database" if cards else "json"
    if not cards:
        cards = load_mock_cards()

    random.shuffle(cards)
    if len(cards) > 1 and cards[0].id == previous_id:
        swap = random.randrange(1, len(cards))
        cards[0], cards[swap] = cards[swap], cards[0]

    return DeckRead(cards=cards, source=source)
