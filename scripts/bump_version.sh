#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# Files containing version strings (all use the same version)
VERSION_FILES=(
  "$ROOT/package.json"
  "$ROOT/apps/web/package.json"
  "$ROOT/packages/api-types/package.json"
  "$ROOT/apps/api/pyproject.toml"
  "$ROOT/apps/api/sqliteviewer/__init__.py"
)

# ── helpers ──────────────────────────────────────────────────────────────

current_version() {
  # Extract version from root package.json
  grep -o '"version": *"[^"]*"' "$ROOT/package.json" | head -1 | sed 's/.*"\([^"]*\)"/\1/'
}

bump_semver() {
  local ver="$1" part="$2"
  local major minor patch
  IFS='.' read -r major minor patch <<< "$ver"

  case "$part" in
    major) echo "$((major + 1)).0.0" ;;
    minor) echo "${major}.$((minor + 1)).0" ;;
    patch) echo "${major}.${minor}.$((patch + 1))" ;;
    *) echo "ERROR: unknown semver part: $part" >&2; exit 2 ;;
  esac
}

# ── main ─────────────────────────────────────────────────────────────────

CURRENT=$(current_version)

if [[ $# -eq 0 ]]; then
  echo "Usage: $0 <major|minor|patch|X.Y.Z>"
  echo "Current version: $CURRENT"
  exit 1
fi

ARG="$1"
case "$ARG" in
  major|minor|patch) NEW=$(bump_semver "$CURRENT" "$ARG") ;;
  *) NEW="$ARG" ;;  # explicit version
esac

# Validate new version looks like semver
if ! echo "$NEW" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+$'; then
  echo "ERROR: invalid version: $NEW" >&2
  exit 2
fi

if [[ "$NEW" == "$CURRENT" ]]; then
  echo "Version unchanged: $CURRENT"
  exit 0
fi

echo "Bumping version: $CURRENT → $NEW"
echo ""

for f in "${VERSION_FILES[@]}"; do
  if [[ ! -f "$f" ]]; then
    echo "ERROR: file not found: $f" >&2
    exit 3
  fi

  if [[ "$f" == *.toml ]]; then
    # pyproject.toml: version = "X.Y.Z"
    sed -i '' "s/^version = \"$CURRENT\"/version = \"$NEW\"/" "$f"
  elif [[ "$f" == */__init__.py ]]; then
    # __init__.py: __version__ = "X.Y.Z"
    sed -i '' "s/__version__ = \"$CURRENT\"/__version__ = \"$NEW\"/" "$f"
  else
    # package.json: "version": "X.Y.Z"
    sed -i '' "s/\"version\": \"$CURRENT\"/\"version\": \"$NEW\"/" "$f"
  fi

  echo "  ✓ $(basename "$(dirname "$f")")/$(basename "$f")"
done

echo ""
echo "Done. Version is now $NEW"
echo "Next: update CHANGELOG.md [Unreleased] → [$NEW], then run release.sh"
