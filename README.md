# french-flash-card

Swipeable French ↔ English flash cards, built with FastAPI and React.

- Choose **French → English** or **English → French** to set which language is on the front.
- Tap a card (or press **Flip**) to see the translation and any notes about it.
- Swipe either way (or press **Next**) for the next card.
- Keyboard: `Space`/`Enter` flips, `←`/`→` moves on.
- Cards are shuffled and none repeats until the whole deck has been seen. Reloading the page starts a new deck.

## Quick start with Docker Compose

You need Docker with the Compose plugin.

1. Create your settings file in the repository root:

   ```sh
   cp .env.example .env
   ```

2. To use your own cards, [set up a Notion database](#notion-database) and fill in `NOTION_API_KEY` and `NOTION_DATABASE_ID`. Skip this to try the app with the sample cards.

3. Build and start:

   ```sh
   docker compose up --build -d
   ```

4. Open http://localhost:8000. The API docs are at http://localhost:8000/docs.

Compose starts two services:

| Service | What it does | Port |
| --- | --- | --- |
| `app` | Runs the database migrations, then serves the frontend and API from one image | 8000 |
| `postgres` | Stores the cards in the `postgres-data` volume | 5432, this computer only |

| Task | Command |
| --- | --- |
| Follow the app logs, including Notion sync results | `docker compose logs -f app` |
| Apply changes to `.env` | `docker compose up -d` |
| Rebuild after changing code | `docker compose up --build -d` |
| Stop | `docker compose down` |
| Stop and **delete the database** | `docker compose down -v` |

`make up` (runs in the foreground) and `make down` are shortcuts, and `make up` creates `.env` if it is missing.

## Environment variables

Settings come from `.env` in the repository root. Never commit it.

| Variable | Used by | Required | Description |
| --- | --- | --- | --- |
| `POSTGRES_USER` | Compose | Yes | User created in the Postgres container. Example value: `flashcards`. |
| `POSTGRES_PASSWORD` | Compose | Yes | Its password. It is placed in a URL, so avoid characters such as `@ : / ? #`. Change the example value. |
| `POSTGRES_DB` | Compose | Yes | Database name. Example value: `flashcards`. |
| `DOCKER_DATABASE_URL` | Compose | Yes | Database address as seen by the `app` container. Keep the value from `.env.example`, which is built from the three settings above. |
| `NOTION_API_KEY` | Compose and native | For Notion sync | Secret token of your Notion integration. |
| `NOTION_DATABASE_ID` | Compose and native | For Notion sync | ID of the Notion database holding the cards. |
| `DATABASE_URL` | Native only | No | Database for runs without Docker. Leave empty to use the sample cards. Compose replaces it with `DOCKER_DATABASE_URL`. |
| `CORS_ORIGINS` | Compose and native | No | JSON list of other web origins allowed to call the API. Not needed when using the app as described here. Default: `'["http://localhost:5173"]'`. |

Postgres applies the three `POSTGRES_*` values only when it first creates the database. To change them later, run `docker compose down -v` first, which deletes the stored cards.

Ports are not set in `.env`. To change one, edit `docker-compose.yml` for Docker, or `Makefile` and `frontend/vite.config.ts` for native runs.

## Notion database

The app copies cards from a Notion database into Postgres. The UI reads from Postgres.

### 1. Create the database

Create a Notion database with these properties. **Names are case-sensitive.**

| Property | Type | Required | Shown in the app |
| --- | --- | --- | --- |
| `French` | Title | Yes | On the card |
| `English` | Text | Yes | On the card |
| `Notes` | Text | No | Under the translation, after flipping |
| `Difficulty` | Select | No | Stored and returned by the API, but not shown yet |

For example:

| French | English | Notes | Difficulty |
| --- | --- | --- | --- |
| J'ai faim | I am hungry | Literally "I have hunger". | Easy |
| Bonjour | Hello | | Easy |

`Difficulty` can have any option names. Other properties are ignored, and rows without both `French` and `English` are skipped.

### 2. Give the app access

1. Create an internal integration at https://www.notion.so/my-integrations with permission to **read content**. Copy its secret into `NOTION_API_KEY`.
2. Open the database in Notion, then choose **•••** → **Connections** and add the integration.
3. Open the database as a full page and copy its link. The database ID is the 32-character code before `?v=`:

   ```
   https://www.notion.so/<workspace>/<database ID>?v=<view ID>
   ```

   Put it in `NOTION_DATABASE_ID`.

Then run `docker compose up -d`. The log shows `Full Notion sync: table now holds N cards` when the cards have arrived.

### When changes appear

| When | What happens |
| --- | --- |
| On startup, then every 24 hours | Full refresh: the table is made to match Notion. Sample cards and cards removed from Notion are deleted. |
| Every 10 minutes | Cards created or edited since the last sync are added or updated. Nothing is deleted. |

An open page picks up synced changes when you reload it or after the current round.

A full refresh leaves the table unchanged if Notion returns an error, no usable cards, or an incomplete result (queries are capped at 10,000 pages). Run a single backend process, or each one will schedule its own jobs.

## Run without Docker

You need [uv](https://docs.astral.sh/uv/), Node.js 22.22+ or 24.15+, and `make`. pnpm is fetched through `npx`.

```sh
make install
make dev
```

Open http://localhost:5173. The API docs are at http://localhost:8000/docs. If you change the frontend port, update `CORS_ORIGINS` to match. Variables already set in your shell take precedence over `.env`.

Without `DATABASE_URL`, cards come from [`backend/app/data/cards.json`](backend/app/data/cards.json). The same file is used if the database is unreachable or empty.

To use your own Postgres, set this in `.env`:

```sh
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/flashcards
```

Then run `make migrate`, which creates the `cards` table and seeds it from the JSON file. Run it again after pulling new migrations. Later edits to the JSON are not copied into an already migrated database. Notion sync also needs this database.

## Continuous integration

[GitHub Actions](.github/workflows/ci.yml) runs `make lint`, `make test` and a Docker image build on every pull request to `main`.

To block merging until all pass, add a ruleset under **Settings → Rules → Rulesets** that targets `main`, requires a pull request, and requires the `lint`, `test` and `build` status checks.

## Releases

Publishing a GitHub release runs [the release workflow](.github/workflows/release.yml), which builds the image and pushes it to `ghcr.io/prithviraj-chaudhuri/french-flash-card:<release name>`. The release name must be a valid image tag, such as `v1.0.1` (no spaces). If the release has no name, its Git tag is used.

To run a released image on its own, with the sample cards:

```sh
docker run -p 8000:8000 ghcr.io/prithviraj-chaudhuri/french-flash-card:<release name>
```

Pass `-e DATABASE_URL=...` to use a database, plus `-e NOTION_API_KEY=...` and `-e NOTION_DATABASE_ID=...` to sync from Notion.

## Development

| Command | Purpose |
| --- | --- |
| `make test` | pytest and Vitest |
| `make lint` | Ruff, Pyright, TypeScript and a production build |
| `make generate-client` | Regenerate `frontend/src/client` after changing the API |

The API has no authentication: anyone who can reach it can read the cards. Docker publishes port 8000 on all network interfaces, so change the mapping to `127.0.0.1:8000:8000` to keep the app to your own computer.
