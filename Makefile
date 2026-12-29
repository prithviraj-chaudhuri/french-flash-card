PNPM ?= npx --yes pnpm@10.34.10
BACKEND_PORT ?= $(shell sed -n 's/^BACKEND_PORT=\([0-9]*\).*/\1/p' .env 2>/dev/null)

.PHONY: install dev dev-backend dev-frontend test lint generate-client migrate up down

.env:
	cp .env.example .env

install: .env
	cd backend && uv sync
	cd frontend && $(PNPM) install

dev: .env
	$(MAKE) -j2 dev-backend dev-frontend

dev-backend: .env
	cd backend && uv run uvicorn app.main:app --reload --port $(or $(BACKEND_PORT),8000)

dev-frontend: .env
	cd frontend && $(PNPM) dev

test:
	cd backend && uv run pytest
	cd frontend && $(PNPM) test

lint:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run pyright
	cd frontend && $(PNPM) build

generate-client:
	cd backend && uv run python -c "import json; from app.main import app; print(json.dumps(app.openapi(), indent=2))" > ../frontend/openapi.json
	cd frontend && $(PNPM) generate-client

migrate: .env
	cd backend && uv run alembic upgrade head

up: .env
	docker compose up --build

down: .env
	docker compose down
