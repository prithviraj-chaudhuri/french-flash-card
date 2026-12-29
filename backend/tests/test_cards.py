from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app
from app.services.cards import build_deck, load_mock_cards

BACKEND_DIR = Path(__file__).resolve().parents[1]
client = TestClient(app)


@pytest.fixture(autouse=True)
def settings_env(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    # Empty values override anything set in the shell or a local .env file,
    # so tests never reach a real database or Notion.
    for name in ("DATABASE_URL", "NOTION_API_KEY", "NOTION_DATABASE_ID"):
        monkeypatch.setenv(name, "")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def use_database(monkeypatch: pytest.MonkeyPatch, url: str) -> None:
    monkeypatch.setenv("DATABASE_URL", url)
    get_settings.cache_clear()


def test_deck_contains_every_mock_card_once() -> None:
    body = client.get("/api/v1/cards/deck").json()

    assert body["source"] == "json"
    ids = [card["id"] for card in body["cards"]]
    assert sorted(ids) == sorted(card.id for card in load_mock_cards())


def test_new_deck_never_starts_with_previous_card() -> None:
    previous_id = load_mock_cards()[0].id

    for _ in range(300):
        assert build_deck(None, previous_id).cards[0].id != previous_id


def test_migrated_database_is_used(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    use_database(monkeypatch, f"sqlite:///{tmp_path / 'cards.db'}")
    command.upgrade(Config(BACKEND_DIR / "alembic.ini"), "head")

    body = client.get("/api/v1/cards/deck").json()

    assert body["source"] == "database"
    assert len(body["cards"]) == len(load_mock_cards())
    # Database ids are generated, so compare the other columns.
    assert {(card["english"], card["french"], card["notes"]) for card in body["cards"]} == {
        (card.english, card.french, card.notes) for card in load_mock_cards()
    }


@pytest.mark.parametrize(
    "url",
    [
        "sqlite:////nonexistent/cards.db",
        "postgresql+psycopg://user:pass@127.0.0.1:1/cards",
    ],
)
def test_unreachable_database_falls_back_to_json(monkeypatch: pytest.MonkeyPatch, url: str) -> None:
    use_database(monkeypatch, url)

    response = client.get("/api/v1/cards/deck")

    assert response.status_code == 200
    assert response.json()["source"] == "json"
