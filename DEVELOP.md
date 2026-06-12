# Developer Guide

This document covers the development workflow for the **sqliteviewer** project — version management, changelog conventions, and the release process.

See `README.md` for project setup, architecture, and API reference.

## Version Management

### Unified Versioning

All packages share a single version number following [Semantic Versioning](https://semver.org/). A version bump updates every package atomically:

| Package | Version file | Field |
|---|---|---|
| Root monorepo | `package.json` | `"version"` |
| Web frontend | `apps/web/package.json` | `"version"` |
| API types | `packages/api-types/package.json` | `"version"` |
| Python CLI | `apps/api/pyproject.toml` | `version` |
| Python runtime | `apps/api/sqliteviewer/__init__.py` | `__version__` |

> **Why unified?** The frontend UI is bundled into the Python wheel; the TypeScript types package is consumed by the frontend. All five move together — independent versioning would add complexity without benefit.

### Version Bump Script

```bash
# Semantic part — auto-increment
./scripts/bump_version.sh patch   # 0.1.0 → 0.1.1
./scripts/bump_version.sh minor   # 0.1.0 → 0.2.0
./scripts/bump_version.sh major   # 0.1.0 → 1.0.0

# Explicit version
./scripts/bump_version.sh 1.2.3

# Via pnpm (shortcut)
pnpm version:bump patch
```

`bump_version.sh` validates that:
- All five version files exist
- The target version is valid semver
- The version actually changes (no-op if re-run with the same value)

It does **not** modify `CHANGELOG.md` — that is handled by `release.sh`.

### Checking the Current Version

```bash
grep '"version"' package.json | head -1
# or
./scripts/bump_version.sh   # prints usage + current version
```

## Changelog

`CHANGELOG.md` follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Every change lands under the `[Unreleased]` section during development, then gets stamped with a version and date at release time.

### Sections

| Section | What goes there |
|---|---|
| `Added` | New features |
| `Changed` | Changes in existing functionality |
| `Deprecated` | Soon-to-be-removed features |
| `Removed` | Now-removed features |
| `Fixed` | Bug fixes |
| `Security` | Vulnerability fixes |

### Conventions

- One change per line, starting with `-`
- Reference related issues or commits where helpful
- Write from the user's perspective: "Added `--read-only` flag" not "Implemented read-only CLI option"
- No empty subsections — remove unused headings

### Example Entry

```markdown
## [Unreleased]

### Added
- Export query results as CSV from the inspector toolbar

### Fixed
- Schema refresh not triggered after DROP TABLE
```

## Release Workflow

### Prerequisites

- Working directory is clean (no uncommitted changes)
- All tests pass (`pnpm test`)
- Changes for this release are listed under `[Unreleased]` in `CHANGELOG.md`

### One-command Release

```bash
pnpm version:release <major|minor|patch>
```

This runs `scripts/release.sh` which executes the full pipeline:

```
Check workspace → Run tests → Bump version → Stamp changelog → Commit → Tag → Push → Build
```

### What Happens at Each Step

| Step | Detail |
|---|---|
| **1. Workspace check** | `git status --porcelain` must be empty |
| **2. Tests** | `pnpm test` (Vitest + pytest) |
| **3. Bump** | `bump_version.sh` updates all 5 version files |
| **4. Changelog** | `[Unreleased]` section gets stamped `[X.Y.Z] - YYYY-MM-DD`; a fresh `[Unreleased]` section is added on top; comparison links are updated |
| **5. Commit** | Version files + CHANGELOG committed as `chore: release vX.Y.Z` |
| **6. Tag** | Annotated* git tag `vX.Y.Z` created |
| **7. Push** | Branch and tag pushed to origin |
| **8. Build** | `pnpm build` — regenerates API types, builds frontend, creates wheel + sdist in `dist/` |

> \*Tags are lightweight; upgrade to annotated (`git tag -a`) by editing `release.sh` if signed releases are needed.

### Release Flow Diagram

```
[Unreleased] entries accumulate in CHANGELOG.md
        │
        ▼
  release.sh called with patch|minor|major
        │
        ├─ 1. Check clean workspace
        ├─ 2. pnpm test
        ├─ 3. bump_version.sh → 5 files updated
        ├─ 4. CHANGELOG.md [Unreleased] → [X.Y.Z]
        ├─ 5. git commit
        ├─ 6. git tag vX.Y.Z
        ├─ 7. git push origin HEAD + tag
        └─ 8. pnpm build → dist/*.whl dist/*.tar.gz
```

### Post-Release

- Release artifacts are in `dist/`
- Attach the wheel/sdist to the Gitee release page (or publish to PyPI)
- The `[Unreleased]` section in `CHANGELOG.md` is empty and ready for the next cycle

### Canceling a Release

If something goes wrong during `release.sh`:

1. **Before push** (steps 1-6): the version files have been bumped and committed locally but not pushed. Reset with:
   ```bash
   git reset --soft HEAD~1     # undo the release commit
   ./scripts/bump_version.sh X.Y.Z  # restore previous version
   ```
   Then fix the issue and re-run.

2. **After push** (step 7): the tag is public. Do not delete or move tags — instead, fix forward with another release (`patch` bump).

## Common Tasks

### After a Feature PR Merges

1. Add an entry under `[Unreleased]` in `CHANGELOG.md` in the same PR
2. Use the appropriate subsection (`Added`, `Changed`, `Fixed`, etc.)

### Preparing a Release

```bash
# 1. Review [Unreleased] entries
cat CHANGELOG.md

# 2. Decide bump size
#    patch — bug fixes, small tweaks
#    minor — new features, non-breaking additions
#    major — breaking changes

# 3. Release
pnpm version:release patch
```

### Hotfix on an Older Release

```bash
# Checkout the release tag as a branch
git checkout -b hotfix/v0.1.1-fix v0.1.0

# ... apply fix ...

# Bump and release from the hotfix branch
pnpm version:release patch   # creates v0.1.1
```

## Scripts Reference

| Script | Purpose | Input |
|---|---|---|
| `scripts/bump_version.sh` | Update version in all package files | `major\|minor\|patch\|X.Y.Z` |
| `scripts/release.sh` | Full release pipeline | `major\|minor\|patch` |
| `scripts/build_package.sh` | Build wheel + sdist | (none) |
| `scripts/build_web_assets.sh` | Build frontend only | (none) |
| `scripts/export_openapi.py` | Export OpenAPI schema from FastAPI | (none) |

## Version History

| Version | Date | Highlights |
|---|---|---|
| 0.1.0 | 2026-06-12 | Initial release — ER diagram, schema browser, SQL inspector, multi-DB, SSE refresh, i18n (en/zh/zh-Hant/ja), read-only mode |

Full details in `CHANGELOG.md`.
