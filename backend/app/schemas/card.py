from typing import Literal

from pydantic import BaseModel, ConfigDict


class CardRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    english: str
    french: str
    notes: str | None = None
    difficulty: str | None = None


class DeckRead(BaseModel):
    cards: list[CardRead]
    source: Literal["database", "json"]
