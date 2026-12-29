from fastapi import APIRouter

from app.api.deps import SessionDep
from app.schemas.card import DeckRead
from app.services.cards import build_deck

router = APIRouter(prefix="/cards", tags=["cards"])


@router.get("/deck", response_model=DeckRead, operation_id="getDeck")
def get_deck(session: SessionDep, previous_id: int | None = None) -> DeckRead:
    return build_deck(session, previous_id)
