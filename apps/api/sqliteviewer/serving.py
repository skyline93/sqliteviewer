from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse

from sqliteviewer.api.app import create_app
from sqliteviewer.static_assets import BUILD_WEB_ASSETS_HINT, get_static_dir, has_web_ui


def _file_response(path: Path) -> FileResponse:
    headers: dict[str, str] = {}
    if path.name == "index.html":
        headers["Cache-Control"] = "no-cache"
    return FileResponse(path, headers=headers)


def _resolve_static_file(static_root: Path, relative_path: str) -> Path | None:
    if not relative_path:
        return None

    candidate = (static_root / relative_path).resolve()
    static_resolved = static_root.resolve()
    if not str(candidate).startswith(str(static_resolved)):
        return None
    if candidate.is_file():
        return candidate
    return None


def create_serving_app(
    databases: dict[str, str] | None = None,
    static_dir: Path | None = None,
    *,
    readonly: bool = False,
) -> FastAPI:
    """Create a combined app that serves the API under /api and the SPA at /."""
    static_root = static_dir if static_dir is not None else get_static_dir()
    api_app = create_app(databases, readonly=readonly)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        async with api_app.router.lifespan_context(api_app):
            yield

    app = FastAPI(title="sqliteviewer", version="0.1.0", lifespan=lifespan)
    app.mount("/api", api_app)

    if has_web_ui(static_root):

        @app.api_route(
            "/{full_path:path}",
            methods=["GET", "HEAD"],
            include_in_schema=False,
        )
        async def serve_spa(full_path: str) -> FileResponse:
            static_file = _resolve_static_file(static_root, full_path)
            if static_file is not None:
                return _file_response(static_file)
            return _file_response(static_root / "index.html")

        return app

    @app.get("/", include_in_schema=False)
    async def ui_not_built() -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={"message": BUILD_WEB_ASSETS_HINT, "api_prefix": "/api"},
        )

    @app.api_route(
        "/{full_path:path}",
        methods=["GET", "HEAD"],
        include_in_schema=False,
    )
    async def ui_not_built_catch_all(full_path: str) -> JSONResponse:
        if full_path.startswith("api"):
            raise HTTPException(status_code=404)
        return JSONResponse(
            status_code=503,
            content={"message": BUILD_WEB_ASSETS_HINT, "api_prefix": "/api"},
        )

    return app
