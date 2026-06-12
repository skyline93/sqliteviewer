#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CHANGELOG="$ROOT/CHANGELOG.md"

# ── helpers ──────────────────────────────────────────────────────────────

current_version() {
  grep -o '"version": *"[^"]*"' "$ROOT/package.json" | head -1 | sed 's/.*"\([^"]*\)"/\1/'
}

require_clean_workspace() {
  if [[ -n "$(git -C "$ROOT" status --porcelain)" ]]; then
    echo "ERROR: working directory is not clean. Commit or stash changes first." >&2
    git -C "$ROOT" status --short
    exit 1
  fi
}

require_unreleased_section() {
  if ! grep -q '^## \[Unreleased\]' "$CHANGELOG"; then
    echo "ERROR: [Unreleased] section not found in CHANGELOG.md" >&2
    exit 1
  fi
}

# ── usage ────────────────────────────────────────────────────────────────

usage() {
  echo "Usage: $0 <major|minor|patch>"
  echo ""
  echo "Performs a full release:"
  echo "  1. Verify clean git workspace"
  echo "  2. Run test suite"
  echo "  3. Bump version across all package files"
  echo "  4. Stamp CHANGELOG.md [Unreleased] -> [vX.Y.Z] - YYYY-MM-DD"
  echo "  5. Commit, tag, and push"
  echo "  6. Build release artifacts"
  echo ""
  echo "Before running, add your changes under the [Unreleased] heading in CHANGELOG.md"
  exit 1
}

# ── main ─────────────────────────────────────────────────────────────────

if [[ $# -eq 0 ]]; then
  usage
fi

ARG="$1"
case "$ARG" in
  major|minor|patch) ;;
  -h|--help) usage ;;
  *) echo "ERROR: expected major, minor, or patch (got: $ARG)" >&2; usage ;;
esac

cd "$ROOT"

CURRENT=$(current_version)
echo "Current version: $CURRENT"

# 1. Clean workspace
echo ""
echo "==> Checking workspace"
require_clean_workspace
echo "  ✓ clean"

# 2. Tests
echo ""
echo "==> Running tests"
pnpm test
echo "  ✓ tests pass"

# 3. Bump version
echo ""
echo "==> Bumping version"
"$ROOT/scripts/bump_version.sh" "$ARG"
NEW=$(current_version)

# 4. Stamp changelog
echo ""
echo "==> Stamping changelog"
require_unreleased_section
TODAY=$(date +%Y-%m-%d)
BASE_URL="https://gitee.com/greene93/sqlite-viewer"

# Replace [Unreleased] heading with fresh [Unreleased] + stamped [$NEW]
awk -v new="$NEW" -v today="$TODAY" '
  /^## \[Unreleased\]/ {
    print "## [Unreleased]"
    print ""
    print "## [" new "] - " today
    next
  }
  { print }
' "$CHANGELOG" > "$CHANGELOG.tmp" && mv "$CHANGELOG.tmp" "$CHANGELOG"

# Add comparison links for the new release
awk -v new="$NEW" -v prev="$CURRENT" -v base="$BASE_URL" '
  /^\[Unreleased\]:/ {
    print "[Unreleased]: " base "/compare/v" new "...HEAD"
    print "[" new "]: " base "/compare/v" prev "...v" new
    next
  }
  { print }
' "$CHANGELOG" > "$CHANGELOG.tmp" && mv "$CHANGELOG.tmp" "$CHANGELOG"

echo "  ✓ CHANGELOG.md stamped"

# 5. Commit and tag
echo ""
echo "==> Committing release"
git add "$ROOT/package.json" \
        "$ROOT/apps/web/package.json" \
        "$ROOT/packages/api-types/package.json" \
        "$ROOT/apps/api/pyproject.toml" \
        "$ROOT/apps/api/sqliteviewer/__init__.py" \
        "$CHANGELOG"

git commit -m "chore: release v$NEW"

echo "==> Tagging v$NEW"
git tag "v$NEW"

# 6. Push
echo ""
echo "==> Pushing"
git push origin HEAD
git push origin "v$NEW"

# 7. Build
echo ""
echo "==> Building release artifacts"
pnpm build

echo ""
echo "──────────────────────────────────────────"
echo "  Release v$NEW complete"
echo "──────────────────────────────────────────"
