from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_engine
from app.main import app
from app.models.card import Card
from app.services import scheduler
from app.services.notion import sync_full, sync_new

BACKEND_DIR = Path(__file__).resolve().parents[1]


def page(page_id: str, french: str, english: str, minute: int = 0) -> dict[str, Any]:
    def text(kind: str, value: str) -> dict[str, Any]:
        return {"type": kind, kind: [{"plain_text": value}] if value else []}

    return {
        "id": page_id,
        "last_edited_time": f"2026-01-01T12:{minute:02}:00.000Z",
        "properties": {
            "French": text("title", french),
            "English": text("rich_text", english),
            "Notes": text("rich_text", ""),
            "Difficulty": {"type": "select", "select": {"name": "Easy"}},
        },
    }


def notion_client(*responses: list[dict[str, Any]]) -> MagicMock:
    """A client whose successive queries return the given result pages."""
    client = MagicMock()
    client.databases.retrieve.return_value = {"data_sources": [{"id": "source"}]}
    client.data_sources.query.side_effect = [
        {"results": results, "has_more": False, "next_cursor": None} for results in responses
    ]
    return client


@pytest.fixture
def database_url(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> str:
    url = f"sqlite:///{tmp_path / 'cards.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    get_settings.cache_clear()
    command.upgrade(Config(BACKEND_DIR / "alembic.ini"), "head")
    return url


@pytest.fixture
def engine(database_url: str) -> Engine:
    return get_engine(database_url)


def rows(engine: Engine) -> dict[str, tuple[int, str]]:
    with Session(engine) as session:
        return {card.french: (card.id, card.english) for card in session.scalars(select(Card))}


def test_full_sync_mirrors_notion_and_keeps_ids(engine: Engine) -> None:
    client = notion_client(
        [page("a", "Un", "One"), page("b", "Deux", "Two"), page("c", "Trois", "")],
        [page("a", "Un", "1")],
    )

    sync_full(engine, client, "db")
    first = rows(engine)
    sync_full(engine, client, "db")

    # The mock seed and the page without English text are not kept.
    assert set(first) == {"Un", "Deux"}
    assert rows(engine) == {"Un": (first["Un"][0], "1")}


def test_incremental_sync_upserts_recent_edits_without_deleting(engine: Engine) -> None:
    client = notion_client(
        [page("a", "Un", "One", minute=30)],
        [page("a", "Un", "1", minute=40), page("b", "Deux", "Two", minute=41)],
    )
    sync_full(engine, client, "db")

    sync_new(engine, client, "db")

    assert {french: english for french, (_, english) in rows(engine).items()} == {
        "Un": "1",
        "Deux": "Two",
    }
    since = client.data_sources.query.call_args.kwargs["filter"]["last_edited_time"]
    assert datetime.fromisoformat(since["on_or_after"]) == datetime(2026, 1, 1, 12, 20, tzinfo=UTC)


@pytest.mark.parametrize("request_status", [None, {"type": "incomplete"}])
def test_full_sync_keeps_table_on_empty_or_incomplete_result(
    engine: Engine, request_status: dict[str, str] | None
) -> None:
    before = rows(engine)
    client = notion_client()
    client.data_sources.query.side_effect = None
    client.data_sources.query.return_value = {
        "results": [page("a", "Un", "One")] if request_status else [],
        "has_more": False,
        "request_status": request_status,
    }

    if request_status:
        with pytest.raises(RuntimeError):
            sync_full(engine, client, "db")
    else:
        sync_full(engine, client, "db")

    assert rows(engine) == before


def test_startup_runs_full_sync_and_schedules_both_jobs(
    database_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("NOTION_API_KEY", "test-key")
    monkeypatch.setenv("NOTION_DATABASE_ID", "db")
    get_settings.cache_clear()
    client = notion_client([page("a", "Un", "One")])
    monkeypatch.setattr(scheduler, "Client", lambda **_: client)
    created = scheduler.create_scheduler(get_settings())
    assert created is not None
    assert {job.id for job in created.get_jobs()} == {"notion_incremental", "notion_full"}

    # Shutting the app down waits for the running startup job.
    with TestClient(app):
        pass

    assert set(rows(get_engine(database_url))) == {"Un"}
