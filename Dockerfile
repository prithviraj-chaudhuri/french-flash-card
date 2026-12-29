FROM node:24-slim AS frontend

WORKDIR /app/frontend
RUN npm install --global pnpm@10.34.10
COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY frontend ./
RUN pnpm build


FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim

WORKDIR /app
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev

COPY backend/alembic.ini ./
COPY backend/alembic ./alembic
COPY backend/app ./app
# FastAPI serves the built frontend from here.
COPY --from=frontend /app/frontend/dist ./app/static

ENV PATH="/app/.venv/bin:$PATH"
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
# Migrations run only when a database is configured; without one the mock data is served.
CMD ["sh", "-c", "if [ -n \"$DATABASE_URL\" ]; then alembic upgrade head || exit 1; fi; exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
