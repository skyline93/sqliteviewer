from __future__ import annotations

from fastapi import APIRouter, Query, Request

from sqliteviewer.api.dependencies import resolve_db_path
from sqliteviewer.schemas.models import TablesResponse
from sqliteviewer.services.introspect import list_tables, open_readonly

router = APIRouter()


@router.get("/tables", response_model=TablesResponse)
async def tables(
    request: Request,
    db_id: str = Query(...),
    include_virtual: bool = Query(default=False),
) -> TablesResponse:
    db_path = resolve_db_path(request.app.state.databases, db_id)
    db = await open_readonly(db_path)
    try:
        items = await list_tables(db, include_virtual=include_virtual)
        return TablesResponse(tables=items)
    finally:
        await db.close()
