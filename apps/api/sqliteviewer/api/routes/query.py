from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request

from sqliteviewer.api.dependencies import resolve_db_path
from sqliteviewer.schemas.models import ErrorResponse, QueryRequest, QueryResponse
from sqliteviewer.services.introspect import open_readonly, open_readwrite
from sqliteviewer.services.query import (
    InvalidSqlError,
    _normalize_sql,
    _validate_readonly_sql,
    _validate_writable_sql,
    execute_read_query,
    execute_write_query,
    is_read_query,
)

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query(
    body: QueryRequest,
    request: Request,
    db_id: str = Query(...),
) -> QueryResponse:
    db_path = resolve_db_path(request.app.state.databases, db_id)
    readonly_mode = request.app.state.readonly

    try:
        if is_read_query(body.sql):
            validated = (
                _validate_readonly_sql(body.sql)
                if readonly_mode
                else _normalize_sql(body.sql)
            )
            db = await open_readonly(db_path)
            try:
                result = await execute_read_query(db, validated, limit=body.limit)
                return QueryResponse(
                    kind="result_set",
                    columns=result.columns,
                    rows=result.rows,
                    row_count=result.row_count,
                    truncated=result.truncated,
                    execution_ms=result.execution_ms,
                )
            finally:
                await db.close()

        if readonly_mode:
            raise InvalidSqlError("Write operations are disabled in read-only mode")

        validated = _validate_writable_sql(body.sql)
        db = await open_readwrite(db_path)
        try:
            result = await execute_write_query(db, validated)
            return QueryResponse(
                kind="mutation",
                rows_affected=result.rows_affected,
                last_insert_rowid=result.last_insert_rowid,
                execution_ms=result.execution_ms,
            )
        finally:
            await db.close()
    except InvalidSqlError as exc:
        raise HTTPException(
            status_code=422,
            detail=ErrorResponse(error="invalid_sql").model_dump(),
        ) from exc
