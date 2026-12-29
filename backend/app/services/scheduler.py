import logging
from datetime import UTC, datetime

from apscheduler.schedulers.background import BackgroundScheduler
from notion_client import Client

from app.core.config import Settings
from app.core.database import get_engine
from app.services.notion import sync_full, sync_new

logger = logging.getLogger(__name__)


def create_scheduler(settings: Settings) -> BackgroundScheduler | None:
    """Return the Notion sync jobs, or ``None`` if the sync is not configured."""
    api_key = settings.notion_api_key.get_secret_value() if settings.notion_api_key else ""
    database_id = settings.notion_database_id
    database_url = settings.database_url
    if not (api_key and database_id and database_url):
        logger.warning(
            "Notion sync disabled: set NOTION_API_KEY, NOTION_DATABASE_ID and DATABASE_URL"
        )
        return None

    args = [get_engine(database_url), Client(auth=api_key), database_id]
    scheduler = BackgroundScheduler(
        timezone=UTC,
        # Run late jobs once instead of dropping them.
        job_defaults={"coalesce": True, "misfire_grace_time": None},
    )
    scheduler.add_job(sync_new, "interval", minutes=10, args=args, id="notion_incremental")
    scheduler.add_job(
        sync_full,
        "interval",
        days=1,
        args=args,
        id="notion_full",
        next_run_time=datetime.now(UTC),  # also run on startup
    )
    return scheduler
