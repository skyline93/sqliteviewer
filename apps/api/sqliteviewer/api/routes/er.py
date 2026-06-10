from __future__ import annotations

from fastapi import APIRouter, Query, Request

from sqliteviewer.api.dependencies import resolve_db_path
from sqliteviewer.schemas.models import ERDiagramResponse
from sqliteviewer.services.er_builder import build_er_diagram
from sqliteviewer.services.introspect import (
    get_all_schemas,
    list_tables,
    open_readonly,
)

router = APIRouter()


@router.get("/er-diagram", response_model=ERDiagramResponse)
async def er_diagram(
    request: Request,
    db_id: str = Query(...),
    include_virtual: bool = Query(default=False),
) -> ERDiagramResponse:
    db_path = resolve_db_path(request.app.state.databases, db_id)
    db = await open_readonly(db_path)
    try:
        summaries = await list_tables(db, include_virtual=include_virtual)
        schemas = await get_all_schemas(db, include_virtual=include_virtual)
        return build_er_diagram(summaries, schemas)
    finally:
        await db.close()
