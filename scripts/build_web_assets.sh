#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WEB="$ROOT/apps/web"

cd "$ROOT"
pnpm install

cd "$WEB"
pnpm run build

echo "Web assets built to apps/api/sqliteviewer/static"
