from __future__ import annotations

import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from sqliteviewer.api.dependencies import resolve_db_path
from sqliteviewer.schemas.models import SchemaVersionResponse
from sqliteviewer.services.schema_events import SchemaEventBus, SchemaMonitor

router = APIRouter()


@router.get("/schema-version", response_model=SchemaVersionResponse)
async def schema_version(request: Request, db_id: str = Query(...)) -> SchemaVersionResponse:
    resolve_db_path(request.app.state.databases, db_id)
    monitor: SchemaMonitor = request.app.state.schema_monitor
    version = monitor.get_version(db_id)
    if version is None:
        db_path = request.app.state.databases[db_id]
        version = await monitor.refresh_version(db_id, db_path)
    if version is None:
        raise HTTPException(status_code=503, detail="Unable to read schema version")
    return SchemaVersionResponse(db_id=db_id, version=version)


@router.get("/schema-events")
async def schema_events(request: Request, db_id: str = Query(...)) -> StreamingResponse:
    resolve_db_path(request.app.state.databases, db_id)
    monitor: SchemaMonitor = request.app.state.schema_monitor
    bus: SchemaEventBus = request.app.state.schema_bus

    async def event_stream() -> AsyncIterator[str]:
        version = monitor.get_version(db_id)
        if version is None:
            db_path = request.app.state.databases[db_id]
            version = await monitor.refresh_version(db_id, db_path)
        connected_payload = json.dumps({"version": version})
        yield f"event: connected\ndata: {connected_payload}\n\n"

        async for new_version in bus.listen(db_id):
            changed_payload = json.dumps({"version": new_version})
            yield f"event: schema_changed\ndata: {changed_payload}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
