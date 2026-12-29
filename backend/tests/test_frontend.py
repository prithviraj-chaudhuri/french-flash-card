from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.frontend import mount_frontend


def test_serves_frontend_without_shadowing_the_api(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<h1>cards</h1>")
    app = FastAPI()
    app.get("/api/health")(lambda: {"status": "ok"})
    mount_frontend(app, tmp_path)
    client = TestClient(app)

    assert client.get("/").text == "<h1>cards</h1>"
    assert client.get("/api/health").json() == {"status": "ok"}
    assert client.get("/api/missing").status_code == 404
