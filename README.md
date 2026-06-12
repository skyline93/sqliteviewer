# sqliteviewer

SQLite schema viewer with modern ER diagram visualization.

## Quick start

Install from source (after building web assets):

```bash
pnpm install
./scripts/build_web_assets.sh
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

sqliteviewer --db-path sample_shop.db --open
```

Open http://127.0.0.1:8000 — the CLI serves both the web UI and API from a single process.

Pass multiple `--db-path` flags to register several databases. The UI provides a dropdown to switch between them.

Future PyPI install:

```bash
pip install sqliteviewer
sqliteviewer --db-path /path/to/database.db
```

## Development

For frontend hot reload, run backend and frontend separately:

```bash
# One-time setup
pnpm install
cd apps/api && python3 -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"

# Terminal 1 — API only (port 8000)
pnpm dev:api

# Terminal 2 — Vite dev server (port 5173)
pnpm dev:web
```

Or run both in parallel:

```bash
pnpm dev
```

Open http://localhost:5173 — the frontend proxies `/api/*` to the backend at `http://127.0.0.1:8000`.

### Tests

```bash
pnpm test
```

Or individually:

```bash
pnpm test:web    # Vitest
pnpm test:api    # pytest
```

### API type generation

When backend schemas change, regenerate shared TypeScript types:

```bash
pnpm generate:api
```

### Release build

One-step package build (web assets + wheel + sdist → `dist/`):

```bash
pnpm build
```

Manual steps:

```bash
./scripts/build_web_assets.sh
cd apps/api
pip install build
python -m build --outdir ../../dist
```

The wheel includes the built UI under `sqliteviewer/static/`.

### Test schema auto-refresh (SSE)

```bash
python scripts/dev/generate_sample_db.py -o sample_shop.db
python scripts/dev/mutate_schema.py --db sample_shop.db   # one DDL change per run
```

## Project structure

```
sqlite-viewer/
├── apps/
│   ├── api/          # Python FastAPI backend (package: sqliteviewer)
│   └── web/          # React + Vite frontend
├── packages/
│   └── api-types/    # OpenAPI-generated TypeScript types
├── scripts/          # Build and dev utilities
└── package.json      # pnpm monorepo root
```

## Suggested test databases

| Database | Location | Notes |
|----------|----------|-------|
| Goal Store | `~/.vibe-trading/goals.db` or configured path | Full FK relationships |
| Jobs | `session-orchestrator/data/jobs.db` | Single table, no FK |
| Sessions | `~/.vibe-trading/sessions.db` | Two tables, no declared FK |

## Features (v0.1)

- ER diagram with React Flow + ELK auto-layout
- Table structure panel with PK/FK/index details
- Sidebar table browser with search
- Multi-database support with header dropdown switcher
- Automatic schema refresh via SSE when database structure changes externally
- Light / dark theme
- SQL inspector — run queries, DML (INSERT/UPDATE/DELETE), and DDL (CREATE/ALTER/DROP)

## CLI options

| Flag | Description |
|------|-------------|
| `--db-path` | SQLite database path (repeatable) |
| `--host` | Bind host (default `127.0.0.1`) |
| `--port` | Bind port (default `8000`) |
| `--api-only` | Serve API at `/` only (for frontend dev) |
| `--open` | Open browser when web UI is available |
| `--read-only` | Disable SQL write operations (INSERT, UPDATE, DELETE, DDL) |

## API

When using the default combined server, all endpoints are under the `/api` prefix.

- `GET /api/health` — returns registered databases, `default_db_id`, and `readonly` flag
- `GET /api/tables?db_id={id}&include_virtual=false`
- `GET /api/schema/{table_name}?db_id={id}`
- `GET /api/er-diagram?db_id={id}&include_virtual=false`
- `GET /api/schema-version?db_id={id}` — schema fingerprint for change detection
- `GET /api/schema-events?db_id={id}` — SSE stream (`connected`, `schema_changed`)
- `POST /api/query?db_id={id}` — body: `{ "sql": "...", "limit": 1000 }` (returns `kind: "result_set"` or `kind: "mutation"`)

With `--api-only`, the same routes are available without the `/api` prefix (e.g. `GET /health`).

All data endpoints require the `db_id` query parameter matching a database registered at startup.
