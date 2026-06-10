from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request

from sqliteviewer.api.dependencies import resolve_db_path
from sqliteviewer.schemas.models import ErrorResponse, TableSchema
from sqliteviewer.services.introspect import (
    InvalidIdentifierError,
    TableNotFoundError,
    get_table_schema,
    open_readonly,
)

router = APIRouter()


@router.get("/schema/{table_name}", response_model=TableSchema)
async def schema(
    table_name: str,
    request: Request,
    db_id: str = Query(...),
) -> TableSchema:
    db_path = resolve_db_path(request.app.state.databases, db_id)
    try:
        db = await open_readonly(db_path)
        try:
            return await get_table_schema(db, table_name)
        finally:
            await db.close()
    except InvalidIdentifierError as exc:
        raise HTTPException(
            status_code=422,
            detail=ErrorResponse(error="invalid_identifier").model_dump(),
        ) from exc
    except TableNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Table not found") from exc
