# french-flash-card

Swipeable French → English flash cards, built with FastAPI and React.

- Tap a card (or press **Flip**) to see the translation and any notes about it.
- Swipe either way (or press **Next**) for the next card.
- Keyboard: `Space`/`Enter` flips, `←`/`→` moves on.
- Cards are shuffled and none repeats until the whole deck has been seen. Reloading the page starts a new deck.

## Configuration

Native and Docker runs both read `.env` in the repository root. [`.env.example`](.env.example) documents every setting. The `make` targets that need `.env` create it from the example if it is missing; if you run `docker compose` directly, run `cp .env.example .env` first. Variables already set in your shell take precedence over the file.

If you change `FRONTEND_PORT`, update `CORS_ORIGINS` to match.

## Run locally

Needs [uv](https://docs.astral.sh/uv/), Node.js 22.22+ or 24.15+, and `make`. pnpm is fetched through `npx`.

```sh
make install
make dev
```

Open http://localhost:5173. The API docs are at http://localhost:8000/docs. Both ports come from `.env`.

## Run with Docker

```sh
make up
```

This starts Postgres, Redis, the backend (which runs the migrations) and the frontend.

## Data source

Without `DATABASE_URL`, cards come from [`backend/app/data/cards.json`](backend/app/data/cards.json). The same file is used if the database is unreachable or empty.

To use your own Postgres, set this in `.env`:

```sh
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/flashcards
```

Then run `make migrate`, which creates the `cards` table (`id`, `english`, `french` and optional `notes`) and seeds it from the JSON file. Run it again after pulling new migrations. Later edits to the JSON are not copied into an already migrated database.

## Development

| Command | Purpose |
| --- | --- |
| `make test` | pytest and Vitest |
| `make lint` | Ruff, Pyright, TypeScript and a production build |
| `make generate-client` | Regenerate `frontend/src/client` after changing the API |

`backend/app/core/security.py` and the `get_current_user` dependency provide JWT helpers (set `SECRET_KEY` to use them). There is no login and no route requires authentication.
