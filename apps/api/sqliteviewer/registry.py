from __future__ import annotations

from pathlib import Path


def build_database_registry(paths: list[Path]) -> dict[str, str]:
    """Build id -> absolute path mapping from database file paths."""
    registry: dict[str, str] = {}
    used_ids: set[str] = set()

    for path in paths:
        resolved = str(path.expanduser().resolve())
        stem = path.stem
        db_id = stem
        if db_id in used_ids:
            suffix = 2
            while f"{stem}_{suffix}" in used_ids:
                suffix += 1
            db_id = f"{stem}_{suffix}"
        used_ids.add(db_id)
        registry[db_id] = resolved

    return registry
