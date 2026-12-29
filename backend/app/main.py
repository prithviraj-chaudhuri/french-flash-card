import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import router as v1_router
from app.core.config import get_settings
from app.core.frontend import mount_frontend
from app.services.scheduler import create_scheduler

# Uvicorn only configures its own loggers.
app_logger = logging.getLogger("app")
app_logger.setLevel(logging.INFO)
log_handler = logging.StreamHandler()
log_handler.setFormatter(logging.Formatter("%(levelname)s:     %(name)s: %(message)s"))
app_logger.addHandler(log_handler)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    scheduler = create_scheduler(get_settings())
    if scheduler:
        # Jobs run in background threads, so startup does not wait for Notion.
        scheduler.start()
    yield
    if scheduler:
        scheduler.shutdown()


app = FastAPI(title="French Flash Cards API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(v1_router)


@app.get("/api/health", operation_id="getHealth")
def health() -> dict[str, str]:
    return {"status": "ok"}


mount_frontend(app, Path(__file__).parent / "static")
