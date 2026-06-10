from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request

from sqliteviewer.api.dependencies import resolve_db_path
from sqliteviewer.schemas.models import ErrorResponse, QueryRequest, QueryResponse
from sqliteviewer.services.introspect import open_readonly
from sqliteviewer.services.query import InvalidSqlError, execute_readonly_query

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query(
    body: QueryRequest,
    request: Request,
    db_id: str = Query(...),
) -> QueryResponse:
    db_path = resolve_db_path(request.app.state.databases, db_id)
    try:
        db = await open_readonly(db_path)
        try:
            result = await execute_readonly_query(db, body.sql, limit=body.limit)
            return QueryResponse(
                columns=result.columns,
                rows=result.rows,
                row_count=result.row_count,
                truncated=result.truncated,
                execution_ms=result.execution_ms,
            )
        finally:
            await db.close()
    except InvalidSqlError as exc:
        raise HTTPException(
            status_code=422,
            detail=ErrorResponse(error="invalid_sql").model_dump(),
        ) from exc
