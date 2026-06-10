from __future__ import annotations

from pathlib import Path

import pytest

from sqliteviewer.services.introspect import (
    InvalidIdentifierError,
    TableNotFoundError,
    get_table_schema,
    list_tables,
    open_readonly,
)


@pytest.mark.asyncio
async def test_list_tables_excludes_sqlite_internal(with_fk_db: Path) -> None:
    db = await open_readonly(str(with_fk_db))
    try:
        tables = await list_tables(db)
        names = {t.name for t in tables}
        assert "goals" in names
        assert "goal_claims" in names
        assert "sqlite_sequence" not in names
        assert all(t.type in {"table", "view"} for t in tables)
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_schema_primary_key_and_foreign_key(with_fk_db: Path) -> None:
    db = await open_readonly(str(with_fk_db))
    try:
        schema = await get_table_schema(db, "goal_claims")
        assert schema.primary_key_columns == ["claim_id"]
        goal_col = next(c for c in schema.columns if c.name == "goal_id")
        assert goal_col.foreign_key is not None
        assert goal_col.foreign_key.referenced_table == "goals"
        assert goal_col.foreign_key.referenced_column == "goal_id"
        assert len(schema.foreign_keys) == 1
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_invalid_table_name_raises(with_fk_db: Path) -> None:
    db = await open_readonly(str(with_fk_db))
    try:
        with pytest.raises(InvalidIdentifierError):
            await get_table_schema(db, "bad-name")
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_table_not_found(with_fk_db: Path) -> None:
    db = await open_readonly(str(with_fk_db))
    try:
        with pytest.raises(TableNotFoundError):
            await get_table_schema(db, "missing_table")
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_virtual_tables_hidden_by_default(virtual_table_db: Path) -> None:
    db = await open_readonly(str(virtual_table_db))
    try:
        tables = await list_tables(db)
        names = {t.name for t in tables}
        assert "documents" in names
        assert "documents_fts" not in names

        tables_with_virtual = await list_tables(db, include_virtual=True)
        virtual_names = {t.name for t in tables_with_virtual}
        assert "documents_fts" in virtual_names
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_indexes_in_schema(with_fk_db: Path) -> None:
    db = await open_readonly(str(with_fk_db))
    try:
        schema = await get_table_schema(db, "goals")
        assert isinstance(schema.indexes, list)
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_no_fk_db_schema(no_fk_db: Path) -> None:
    db = await open_readonly(str(no_fk_db))
    try:
        schema = await get_table_schema(db, "messages")
        assert schema.foreign_keys == []
        assert all(c.foreign_key is None for c in schema.columns)
        assert len(schema.indexes) >= 1
    finally:
        await db.close()
