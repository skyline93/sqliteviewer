from __future__ import annotations

from fastapi import APIRouter, Request

from sqliteviewer.schemas.models import DatabaseInfo, HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    databases = request.app.state.databases
    db_list = [
        DatabaseInfo(id=db_id, db_path=path) for db_id, path in databases.items()
    ]
    default_db_id = next(iter(databases), "")
    return HealthResponse(
        databases=db_list,
        default_db_id=default_db_id,
        readonly=request.app.state.readonly,
    )
