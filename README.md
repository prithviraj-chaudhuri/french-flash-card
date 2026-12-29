# french-flash-card

Swipeable French ↔ English flash cards, built with FastAPI and React.

- Choose **French → English** or **English → French** to set which language is on the front.

- Tap a card (or press **Flip**) to see the translation and any notes about it.
- Swipe either way (or press **Next**) for the next card.
- Keyboard: `Space`/`Enter` flips, `←`/`→` moves on.
- Cards are shuffled and none repeats until the whole deck has been seen. Reloading the page starts a new deck.

## Configuration

Native and Docker runs both read `.env` in the repository root. [`.env.example`](.env.example) documents every setting. The `make` targets that need `.env` create it from the example if it is missing; if you run `docker compose` directly, run `cp .env.example .env` first. Variables already set in your shell take precedence over the file.

Ports are not set in `.env`. Native runs use 5173 for the frontend and 8000 for the backend. Docker uses 8000 for the app and 5432 for Postgres. To change one, edit `docker-compose.yml` for Docker, or `Makefile` and `frontend/vite.config.ts` for native runs. If you change the native frontend port, update `CORS_ORIGINS` to match.

## Run locally

Needs [uv](https://docs.astral.sh/uv/), Node.js 22.22+ or 24.15+, and `make`. pnpm is fetched through `npx`.

```sh
make install
make dev
```

Open http://localhost:5173. The API docs are at http://localhost:8000/docs.

## Continuous integration

[GitHub Actions](.github/workflows/ci.yml) runs `make lint`, `make test` and a Docker image build on every pull request to `main`.

To block merging until all pass, add a ruleset under **Settings → Rules → Rulesets** that targets `main`, requires a pull request, and requires the `lint`, `test` and `build` status checks.

## Releases

Publishing a GitHub release runs [the release workflow](.github/workflows/release.yml), which builds the image and pushes it to `ghcr.io/prithviraj-chaudhuri/french-flash-card:<release name>`. The release name must be a valid image tag, such as `v1.0.0` (no spaces). If the release has no name, its Git tag is used.

```sh
docker run -p 8000:8000 ghcr.io/prithviraj-chaudhuri/french-flash-card:v1.0.0
```

## Run with Docker

```sh
make up
```

This starts Postgres and the app, then open http://localhost:8000. The frontend and backend are built into one image by the root [`Dockerfile`](Dockerfile): FastAPI serves both, after running the migrations. Compose connects to the database using `DOCKER_DATABASE_URL`, not `DATABASE_URL`.

The image also runs on its own, with the mock data unless you pass `DATABASE_URL`:

```sh
docker build -t french-flash-card .
docker run -p 8000:8000 french-flash-card
```

## Data source

Without `DATABASE_URL`, cards come from [`backend/app/data/cards.json`](backend/app/data/cards.json). The same file is used if the database is unreachable or empty.

To use your own Postgres, set this in `.env`:

```sh
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/flashcards
```

Then run `make migrate`, which creates the `cards` table and seeds it from the JSON file. Run it again after pulling new migrations. Later edits to the JSON are not copied into an already migrated database.

## Notion sync

The backend can fill the `cards` table from a Notion database:

1. Create a Notion integration and share the database with it.
2. In `.env`, set `NOTION_API_KEY` and `NOTION_DATABASE_ID`. Native runs also need `DATABASE_URL`, followed by `make migrate`; `make up` provides both.
3. Restart the backend.

| Notion property | Type | Column |
| --- | --- | --- |
| `French` | title | `french` |
| `English` | rich text | `english` |
| `Notes` | rich text | `notes` |
| `Difficulty` | select | `difficulty` |

Pages without both French and English text are skipped.

| When | What happens |
| --- | --- |
| On startup, then every 24 hours | Full refresh: the table is made to match Notion. Seeded mock cards and cards removed from Notion are deleted. |
| Every 10 minutes | Cards created or edited since the last sync are added or updated. Nothing is deleted. |

A full refresh leaves the table unchanged if Notion returns an error, no usable cards, or an incomplete result (queries are capped at 10,000 pages). Run a single backend process, or each one will schedule its own jobs.

## Development

| Command | Purpose |
| --- | --- |
| `make test` | pytest and Vitest |
| `make lint` | Ruff, Pyright, TypeScript and a production build |
| `make generate-client` | Regenerate `frontend/src/client` after changing the API |

The API has no authentication: anyone who can reach it can read the cards.
