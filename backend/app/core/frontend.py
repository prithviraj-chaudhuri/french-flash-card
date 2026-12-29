from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles


def mount_frontend(app: FastAPI, directory: Path) -> None:
    """Serve the built frontend at "/", if it exists (it does in the Docker image).

    Call after the API routes are registered so that they take precedence.
    """
    if directory.is_dir():
        app.mount("/", StaticFiles(directory=directory, html=True), name="frontend")
