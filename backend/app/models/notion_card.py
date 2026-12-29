from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class NotionCard:
    """A card as read from Notion, before it is stored."""

    notion_page_id: str
    english: str
    french: str
    notes: str | None
    difficulty: str | None
    last_edited_time: datetime
