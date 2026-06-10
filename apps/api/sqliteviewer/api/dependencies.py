from __future__ import annotations

from fastapi import HTTPException, Request

from sqliteviewer.schemas.models import ErrorResponse


def resolve_db_path(databases: dict[str, str], db_id: str) -> str:
    if db_id not in databases:
        raise HTTPException(
            status_code=404,
            detail=ErrorResponse(error="database_not_found").model_dump(),
        )
    return databases[db_id]


def get_databases(request: Request) -> dict[str, str]:
    return request.app.state.databases
