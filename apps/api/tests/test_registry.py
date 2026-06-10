from __future__ import annotations

from pathlib import Path

from sqliteviewer.registry import build_database_registry


def test_build_database_registry_unique_ids(tmp_path: Path) -> None:
    db1 = tmp_path / "sample_shop.db"
    db2 = tmp_path / "goals.db"
    db1.touch()
    db2.touch()

    registry = build_database_registry([db1, db2])

    assert registry == {
        "sample_shop": str(db1.resolve()),
        "goals": str(db2.resolve()),
    }


def test_build_database_registry_deduplicates_stem(tmp_path: Path) -> None:
    db1 = tmp_path / "goals.db"
    sub = tmp_path / "subdir"
    sub.mkdir()
    db2 = sub / "goals.db"
    db1.touch()
    db2.touch()

    registry = build_database_registry([db1, db2])

    assert "goals" in registry
    assert "goals_2" in registry
    assert len(registry) == 2
