from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Card(Base):
    __tablename__ = "cards"

    id: Mapped[int] = mapped_column(primary_key=True)
    english: Mapped[str] = mapped_column(Text)
    french: Mapped[str] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)
    difficulty: Mapped[str | None] = mapped_column(String(100))
    # Both are null for the seeded mock cards.
    notion_page_id: Mapped[str | None] = mapped_column(String(36), unique=True)
    last_edited_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
