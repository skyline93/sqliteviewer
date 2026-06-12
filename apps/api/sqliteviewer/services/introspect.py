from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Optional

import aiosqlite

from sqliteviewer.schemas.models import (
    ColumnSchema,
    ForeignKeyConstraint,
    ForeignKeyRef,
    IndexSchema,
    TableSchema,
    TableSummary,
)

IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

VIRTUAL_PATTERNS = ("VIRTUAL", "USING fts5", "USING fts4", "USING rtree")


class InvalidIdentifierError(ValueError):
    pass


class TableNotFoundError(LookupError):
    pass


class DatabaseError(Exception):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(message)


def validate_identifier(name: str) -> str:
    if not IDENTIFIER_RE.match(name):
        raise InvalidIdentifierError(f"Invalid identifier: {name}")
    return name


def quote_identifier(name: str) -> str:
    validate_identifier(name)
    return f'"{name}"'


def _connect_error_from_operational(exc: aiosqlite.OperationalError) -> DatabaseError:
    message = str(exc).lower()
    if "locked" in message:
        return DatabaseError("database_locked", str(exc))
    if "malformed" in message or "corrupt" in message or "not a database" in message:
        return DatabaseError("database_corrupt", str(exc))
    return DatabaseError("database_error", str(exc))


async def open_readonly(db_path: str) -> aiosqlite.Connection:
    path = Path(db_path).resolve()
    if not path.is_file():
        raise DatabaseError("database_not_found", f"Database file not found: {path}")
    uri = f"file:{path}?mode=ro"
    try:
        return await aiosqlite.connect(uri, uri=True)
    except aiosqlite.OperationalError as exc:
        raise _connect_error_from_operational(exc) from exc


async def open_readwrite(db_path: str) -> aiosqlite.Connection:
    path = Path(db_path).resolve()
    if not path.is_file():
        raise DatabaseError("database_not_found", f"Database file not found: {path}")
    try:
        return await aiosqlite.connect(str(path))
    except aiosqlite.OperationalError as exc:
        raise _connect_error_from_operational(exc) from exc


def _is_virtual_table(sql: Optional[str]) -> bool:
    if not sql:
        return False
    upper = sql.upper()
    return any(pattern in upper for pattern in VIRTUAL_PATTERNS)


async def list_tables(
    db: aiosqlite.Connection,
    *,
    include_virtual: bool = False,
) -> list[TableSummary]:
    async with db.execute(
        """
        SELECT name, type, sql FROM sqlite_master
        WHERE type IN ('table', 'view')
          AND name NOT LIKE 'sqlite_%'
        ORDER BY type, name
        """
    ) as cursor:
        rows = await cursor.fetchall()

    tables: list[TableSummary] = []
    for name, obj_type, sql in rows:
        if obj_type == "view":
            tables.append(TableSummary(name=name, type="view", hidden=False))
            continue

        is_virtual = _is_virtual_table(sql)
        if is_virtual:
            if include_virtual:
                tables.append(TableSummary(name=name, type="virtual", hidden=True))
            continue

        tables.append(TableSummary(name=name, type="table", hidden=False))

    return tables


async def _table_exists(db: aiosqlite.Connection, table_name: str) -> bool:
    async with db.execute(
        """
        SELECT 1 FROM sqlite_master
        WHERE type IN ('table', 'view') AND name = ?
        """,
        (table_name,),
    ) as cursor:
        return await cursor.fetchone() is not None


async def get_table_schema(db: aiosqlite.Connection, table_name: str) -> TableSchema:
    validate_identifier(table_name)
    if not await _table_exists(db, table_name):
        raise TableNotFoundError(table_name)

    async with db.execute(
        "SELECT type, sql FROM sqlite_master WHERE name = ?",
        (table_name,),
    ) as cursor:
        row = await cursor.fetchone()
    obj_type = row[0]
    sql = row[1]

    if obj_type == "view":
        table_type = "view"
    elif _is_virtual_table(sql):
        table_type = "virtual"
    else:
        table_type = "table"

    quoted = quote_identifier(table_name)

    async with db.execute(f"PRAGMA table_info({quoted})") as cursor:
        info_rows = await cursor.fetchall()

    fk_groups = await _fetch_foreign_keys(db, quoted)
    column_fk_map = _build_column_fk_map(fk_groups)
    indexes = await _fetch_indexes(db, quoted)

    columns: list[ColumnSchema] = []
    primary_key_columns: list[str] = []

    for _cid, name, col_type, notnull, default_value, pk in info_rows:
        is_pk = bool(pk)
        if is_pk:
            primary_key_columns.append(name)
        fk_ref = column_fk_map.get(name)
        columns.append(
            ColumnSchema(
                name=name,
                type=col_type or "",
                primary_key=is_pk,
                not_null=bool(notnull),
                default=default_value,
                foreign_key=fk_ref,
            )
        )

    return TableSchema(
        name=table_name,
        type=table_type,
        columns=columns,
        primary_key_columns=primary_key_columns,
        foreign_keys=fk_groups,
        indexes=indexes,
    )


async def _fetch_foreign_keys(
    db: aiosqlite.Connection,
    quoted_table: str,
) -> list[ForeignKeyConstraint]:
    async with db.execute(f"PRAGMA foreign_key_list({quoted_table})") as cursor:
        rows = await cursor.fetchall()

    grouped: dict[int, dict[str, Any]] = {}
    for fk_id, seq, ref_table, from_col, to_col, on_update, on_delete, _match in rows:
        if fk_id not in grouped:
            grouped[fk_id] = {
                "columns": [],
                "referenced_columns": [],
                "referenced_table": ref_table,
                "on_update": on_update or "NO ACTION",
                "on_delete": on_delete or "NO ACTION",
            }
        entry = grouped[fk_id]
        entry["columns"].append((seq, from_col))
        entry["referenced_columns"].append((seq, to_col))

    constraints: list[ForeignKeyConstraint] = []
    for entry in grouped.values():
        from_cols = [col for _, col in sorted(entry["columns"], key=lambda x: x[0])]
        to_cols = [
            col for _, col in sorted(entry["referenced_columns"], key=lambda x: x[0])
        ]
        constraints.append(
            ForeignKeyConstraint(
                columns=from_cols,
                referenced_table=entry["referenced_table"],
                referenced_columns=to_cols,
                on_delete=entry["on_delete"],
                on_update=entry["on_update"],
            )
        )
    return constraints


def _build_column_fk_map(
    fk_groups: list[ForeignKeyConstraint],
) -> dict[str, ForeignKeyRef]:
    column_map: dict[str, ForeignKeyRef] = {}
    for fk in fk_groups:
        if len(fk.columns) != 1 or len(fk.referenced_columns) != 1:
            continue
        column_map[fk.columns[0]] = ForeignKeyRef(
            referenced_table=fk.referenced_table,
            referenced_column=fk.referenced_columns[0],
            on_delete=fk.on_delete,
            on_update=fk.on_update,
        )
    return column_map


async def _fetch_indexes(
    db: aiosqlite.Connection,
    quoted_table: str,
) -> list[IndexSchema]:
    async with db.execute(f"PRAGMA index_list({quoted_table})") as cursor:
        index_rows = await cursor.fetchall()

    indexes: list[IndexSchema] = []
    for _seq, index_name, unique, _origin, _partial in index_rows:
        if index_name.startswith("sqlite_autoindex"):
            continue
        quoted_index = quote_identifier(index_name)
        async with db.execute(f"PRAGMA index_info({quoted_index})") as info_cursor:
            info_rows = await info_cursor.fetchall()
        columns = [row[2] for row in info_rows if row[2] is not None]
        indexes.append(
            IndexSchema(name=index_name, unique=bool(unique), columns=columns)
        )
    return indexes


async def get_all_schemas(
    db: aiosqlite.Connection,
    *,
    include_virtual: bool = False,
) -> dict[str, TableSchema]:
    summaries = await list_tables(db, include_virtual=include_virtual)
    schemas: dict[str, TableSchema] = {}
    for summary in summaries:
        if summary.hidden and not include_virtual:
            continue
        schemas[summary.name] = await get_table_schema(db, summary.name)
    return schemas
