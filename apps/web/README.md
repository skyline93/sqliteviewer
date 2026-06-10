# sqliteviewer (Web)

React + Vite frontend for the sqliteviewer SQLite schema browser.

## Development

From the repo root:

```bash
pnpm install
pnpm dev:web
```

Requires the API running separately (`pnpm dev:api`).

## Scripts

| Command | Description |
|---------|-------------|
| `pnpm dev` | Vite dev server (port 5173) |
| `pnpm build` | Typecheck + production build to `apps/api/sqliteviewer/static/` |
| `pnpm test:run` | Vitest unit tests |
| `pnpm lint` | ESLint |

API types are shared via `@sqliteviewer/api-types` (generated from OpenAPI).
