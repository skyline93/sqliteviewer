# sqliteviewer

<p align="center">
  <img src="https://img.shields.io/badge/version-0.1.0-blue" alt="Version 0.1.0">
  <img src="https://img.shields.io/badge/python-≥3.11-blue" alt="Python ≥3.11">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License">
</p>

**Instant SQLite explorer.** Point it at any SQLite database and get a visual ER diagram, table inspector, and full SQL query console — all from a single command. No config, no signup, no cloud dependency.

## What is sqliteviewer?

You have a SQLite database and want to see what is inside it. Maybe it is from a side project, maybe a production backup, maybe something you downloaded. Instead of opening a generic SQLite GUI or writing `SELECT * FROM sqlite_master` by hand, you run:

```bash
sqliteviewer --db-path your-database.db --open
```

A browser tab opens showing:

- **ER diagram** — auto-laid-out graph of every table and foreign-key relationship
- **Table inspector** — columns, types, primary keys, foreign keys, and indexes per table
- **SQL console** — write and run any query (SELECT, INSERT, UPDATE, DELETE, DDL) with syntax highlighting
- **Multi-DB switcher** — register several databases at once and switch between them in the header

All rendered in a modern dark/light UI. No data leaves your machine — everything runs locally.

## Features

| Feature | Why you care |
|---|---|
| 🔷 **ER diagram** | See your whole schema at a glance with React Flow + ELK auto-layout |
| 🔍 **Table inspector** | Click any table to see columns, PKs, FKs, indexes, and constraints |
| 📝 **SQL console** | Run any SQL — SELECT, DML, DDL — with CodeMirror syntax highlighting |
| 🔗 **Multi-database** | Register several `.db` files and switch between them in the UI |
| 🔄 **Live schema refresh** | The UI updates automatically when another process changes the schema (SSE) |
| 🌐 **i18n** | English, 中文, 繁體中文, 日本語 |
| 🔒 **Read-only mode** | Serve databases safely with `--read-only` to disable write operations |
| 🐍 **Zero dependencies beyond Python** | The frontend is bundled in the wheel — `pip install` is all you need |

### Screenshots

<details>
<summary>Click to expand</summary>

> TODO: add screenshots of the ER diagram, table inspector, and SQL console. Contributions welcome.

</details>

## Quick Start

```bash
pip install sqliteviewer
sqliteviewer --db-path your-database.db --open
```

That is it. Open http://127.0.0.1:8000 and explore.

For now (pre-PyPI), install from source:

```bash
git clone git@gitee.com:greene93/sqlite-viewer.git
cd sqlite-viewer
pnpm install && pnpm build
cd apps/api
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
sqliteviewer --db-path sample_shop.db --open
```

### Multiple databases

```bash
sqliteviewer --db-path prod.db --db-path staging.db --db-path analytics.db --open
```

The UI shows a dropdown to switch between them. Each database keeps its own schema view and query history.

## Installation

### From PyPI (coming soon)

```bash
pip install sqliteviewer
```

The wheel bundles the frontend — Python 3.11+ is the only prerequisite.

### From source

```bash
git clone git@gitee.com:greene93/sqlite-viewer.git
cd sqlite-viewer

# Build the frontend and Python wheel
pnpm install
pnpm build

# Install the built wheel
pip install dist/sqliteviewer-*.whl
```

### Development install

For frontend hot reload and API type generation, see [DEVELOP.md](DEVELOP.md).

## Usage

### CLI

```bash
# Explore a single database
sqliteviewer --db-path ./data.db --open

# Register multiple databases
sqliteviewer --db-path app.db --db-path logs.db --port 8080

# Read-only mode — blocks INSERT, UPDATE, DELETE, DDL
sqliteviewer --db-path production.db --read-only

# API only — for frontend development (serves API at /, no UI)
sqliteviewer --api-only --db-path sample_shop.db
```

### CLI reference

| Flag | Description |
|---|---|
| `--db-path PATH` | SQLite database path (repeatable for multi-DB) |
| `--host HOST` | Bind address (default: `127.0.0.1`) |
| `--port PORT` | Bind port (default: `8000`) |
| `--read-only` | Block SQL write operations |
| `--api-only` | Serve API only — use with separate Vite dev server |
| `--open` | Open browser on startup |

### API

All endpoints are served under `/api` by default (or `/` with `--api-only`). Every endpoint needs a `db_id` query parameter.

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/health` | Registered databases, `readonly` status, default DB |
| `GET` | `/api/tables` | List all tables and views |
| `GET` | `/api/schema/{table}` | Column details, PKs, FKs, indexes for one table |
| `GET` | `/api/er-diagram` | Full ER graph — nodes, edges, relationship metadata |
| `GET` | `/api/schema-version` | Schema fingerprint for change detection |
| `GET` | `/api/schema-events` | SSE stream (`connected`, `schema_changed` events) |
| `POST` | `/api/query` | Execute SQL — returns `result_set` or `mutation` |

<details>
<summary>Example: run a query</summary>

```bash
curl -s http://127.0.0.1:8000/api/query?db_id=default \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT * FROM goals LIMIT 3", "limit": 10}' | jq
```

```json
{
  "kind": "result_set",
  "columns": ["id", "name", "status"],
  "rows": [
    {"id": 1, "name": "Learn Rust", "status": "done"},
    {"id": 2, "name": "Ship MVP", "status": "in_progress"}
  ],
  "row_count": 2,
  "truncated": false,
  "execution_ms": 1.2
}
```
</details>

## Project structure

```
sqlite-viewer/
├── apps/
│   ├── api/          # Python FastAPI backend (package: sqliteviewer)
│   └── web/          # React + Vite frontend
├── packages/
│   └── api-types/    # OpenAPI-generated TypeScript types
├── scripts/          # Build, version bump, and release automation
├── CHANGELOG.md      # Per-release change log
├── DEVELOP.md        # Developer guide (version mgmt, release workflow)
└── package.json      # pnpm monorepo root
```

## Contributing

Bug reports, feature requests, and pull requests are welcome.

- **Report a bug** — open an issue on [Gitee](https://gitee.com/greene93/sqlite-viewer/issues)
- **Submit a PR** — fork, branch from `dev`, and open a pull request
- **Development workflow** — see [DEVELOP.md](DEVELOP.md) for dev setup, version management, and the release process

## License

MIT — see [LICENSE](LICENSE) (if a LICENSE file is present) or the metadata in `pyproject.toml`.

## Acknowledgements

Built with:

- [FastAPI](https://fastapi.tiangolo.com/) — Python API framework
- [React](https://react.dev/) + [Vite](https://vite.dev/) — frontend
- [React Flow](https://reactflow.dev/) + [ELK](https://www.eclipse.org/elk/) — ER diagram layout
- [CodeMirror](https://codemirror.net/) — SQL editor
- [Zustand](https://zustand.docs.pmnd.rs/) — state management
- [Tailwind CSS](https://tailwindcss.com/) — styling
- [Radix UI](https://www.radix-ui.com/) — accessible primitives
- [i18next](https://www.i18next.com/) — internationalization
