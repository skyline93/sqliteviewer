from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from sqliteviewer.api.routes import er, events, health, query, schema, tables
from sqliteviewer.schemas.models import ErrorResponse
from sqliteviewer.services.introspect import DatabaseError
from sqliteviewer.services.schema_events import SchemaEventBus, SchemaMonitor


def create_app(
    databases: dict[str, str] | None = None,
    *,
    readonly: bool = False,
) -> FastAPI:
    registry = dict(databases) if databases else {}

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        bus = SchemaEventBus()
        monitor = SchemaMonitor(registry, bus)
        task = asyncio.create_task(monitor.run())
        app.state.schema_bus = bus
        app.state.schema_monitor = monitor
        yield
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    app = FastAPI(title="sqliteviewer", version="0.1.0", lifespan=lifespan)
    app.state.databases = registry
    app.state.readonly = readonly

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.exception_handler(DatabaseError)
    async def database_error_handler(
        _request: Request, exc: DatabaseError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content=ErrorResponse(error=exc.code).model_dump(),
        )

    app.include_router(health.router)
    app.include_router(tables.router)
    app.include_router(schema.router)
    app.include_router(er.router)
    app.include_router(events.router)
    app.include_router(query.router)

    return app
