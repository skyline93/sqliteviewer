from __future__ import annotations

import re
import time
from dataclasses import dataclass
from typing import Any

import aiosqlite

READ_START = frozenset({"SELECT", "WITH", "PRAGMA", "EXPLAIN"})

FORBIDDEN_KEYWORDS = re.compile(
    r"\b("
    r"INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|ATTACH|DETACH|REPLACE|"
    r"VACUUM|REINDEX|TRUNCATE|GRANT|REVOKE"
    r")\b",
    re.IGNORECASE,
)

WRITABLE_FORBIDDEN_KEYWORDS = re.compile(
    r"\b(ATTACH|DETACH)\b",
    re.IGNORECASE,
)

LIMIT_RE = re.compile(r"\blimit\b", re.IGNORECASE)


class InvalidSqlError(ValueError):
    pass


@dataclass(frozen=True)
class QueryResult:
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    truncated: bool
    execution_ms: float


@dataclass(frozen=True)
class MutationResult:
    rows_affected: int
    last_insert_rowid: int | None
    execution_ms: float


def _normalize_sql(sql: str) -> str:
    stripped = sql.strip()
    if not stripped:
        raise InvalidSqlError("SQL must not be empty")
    if ";" in stripped.rstrip(";"):
        raise InvalidSqlError("Multiple statements are not allowed")
    return stripped.rstrip(";")


def _first_token(sql: str) -> str:
    return _normalize_sql(sql).lstrip("(").split(None, 1)[0].upper()


def is_read_query(sql: str) -> bool:
    return _first_token(sql) in READ_START


def _validate_readonly_sql(sql: str) -> str:
    normalized = _normalize_sql(sql)
    if FORBIDDEN_KEYWORDS.search(normalized):
        raise InvalidSqlError("Only read-only queries are allowed")

    first_token = normalized.lstrip("(").split(None, 1)[0].upper()
    if first_token not in READ_START:
        raise InvalidSqlError(
            "Query must start with SELECT, WITH, PRAGMA, or EXPLAIN"
        )
    return normalized


def _validate_writable_sql(sql: str) -> str:
    normalized = _normalize_sql(sql)
    if WRITABLE_FORBIDDEN_KEYWORDS.search(normalized):
        raise InvalidSqlError("ATTACH and DETACH are not allowed")
    return normalized


def _apply_row_limit(sql: str, limit: int) -> str:
    if LIMIT_RE.search(sql):
        return sql
    return f"{sql} LIMIT {limit + 1}"


def _serialize_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if isinstance(value, (int, float, str, bool)):
        return value
    return str(value)


async def execute_read_query(
    db: aiosqlite.Connection,
    sql: str,
    *,
    limit: int = 1000,
) -> QueryResult:
    limited_sql = _apply_row_limit(sql, limit)

    await db.execute("PRAGMA busy_timeout = 5000")
    db.row_factory = aiosqlite.Row

    started = time.perf_counter()
    try:
        async with db.execute(limited_sql) as cursor:
            raw_rows = await cursor.fetchall()
            columns = [desc[0] for desc in cursor.description or ()]
    except aiosqlite.OperationalError as exc:
        raise InvalidSqlError(str(exc)) from exc
    finally:
        execution_ms = (time.perf_counter() - started) * 1000

    truncated = len(raw_rows) > limit
    if truncated:
        raw_rows = raw_rows[:limit]

    rows = [
        {col: _serialize_value(row[col]) for col in columns} for row in raw_rows
    ]

    return QueryResult(
        columns=columns,
        rows=rows,
        row_count=len(rows),
        truncated=truncated,
        execution_ms=round(execution_ms, 2),
    )


async def execute_write_query(
    db: aiosqlite.Connection,
    sql: str,
) -> MutationResult:
    await db.execute("PRAGMA busy_timeout = 5000")

    started = time.perf_counter()
    try:
        async with db.execute(sql) as cursor:
            rows_affected = cursor.rowcount
            last_insert_rowid = cursor.lastrowid
        await db.commit()
    except aiosqlite.OperationalError as exc:
        raise InvalidSqlError(str(exc)) from exc
    finally:
        execution_ms = (time.perf_counter() - started) * 1000

    return MutationResult(
        rows_affected=rows_affected,
        last_insert_rowid=last_insert_rowid if last_insert_rowid != 0 else None,
        execution_ms=round(execution_ms, 2),
    )


# Backward-compatible aliases for existing imports/tests during transition.
execute_readonly_query = execute_read_query
