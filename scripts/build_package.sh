#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
API="$ROOT/apps/api"
DIST="$ROOT/dist"

echo "==> Building web assets"
"$ROOT/scripts/build_web_assets.sh"

if [[ -f "$API/.venv/bin/activate" ]]; then
  # shellcheck disable=SC1091
  source "$API/.venv/bin/activate"
fi

echo "==> Installing build tooling"
python3 -m pip install -q build

echo "==> Building Python packages -> $DIST"
rm -rf "$DIST"
mkdir -p "$DIST"

cd "$API"
python3 -m build --outdir "$DIST"

echo ""
echo "Done. Release artifacts:"
ls -lh "$DIST"
