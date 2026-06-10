# sqliteviewer (API)

Python FastAPI backend for the sqliteviewer read-only SQLite schema browser.

## Quick start

```bash
# From repo root — build web assets first
../../scripts/build_web_assets.sh

python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

sqliteviewer --db-path /path/to/database.db
```

Combined server runs at `http://127.0.0.1:8000/` (UI + API at `/api/*`).

For frontend development with Vite:

```bash
sqliteviewer --api-only --db-path /path/to/database.db
```

API-only mode serves routes at the root (e.g. `GET /health`).

## Package layout

```
sqliteviewer/
├── api/           # FastAPI app, routes, dependencies
├── services/      # Domain logic (introspect, query, ER builder, SSE)
├── schemas/       # Pydantic request/response models
├── cli.py         # Typer CLI entry point
└── serving.py     # Combined API + SPA static server
```

## Endpoints (combined server)

- `GET /api/health`
- `GET /api/tables?db_id={id}&include_virtual=false`
- `GET /api/schema/{table_name}?db_id={id}`
- `GET /api/er-diagram?db_id={id}&include_virtual=false`
- `GET /api/schema-version?db_id={id}`
- `GET /api/schema-events?db_id={id}`
- `POST /api/query?db_id={id}`

## Tests

```bash
pytest -v
```
