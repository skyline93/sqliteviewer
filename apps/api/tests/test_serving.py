from __future__ import annotations

from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from sqliteviewer.serving import create_serving_app
from sqliteviewer.static_assets import BUILD_WEB_ASSETS_HINT


@pytest.fixture
def static_dir(tmp_path: Path) -> Path:
    directory = tmp_path / "static"
    directory.mkdir()
    (directory / "index.html").write_text("<!doctype html><html><body>ui</body></html>")
    assets = directory / "assets"
    assets.mkdir()
    (assets / "app.js").write_text("console.log('app')")
    (directory / "favicon.svg").write_text("<svg></svg>")
    return directory


@pytest.fixture
async def serving_client(with_fk_db: Path, static_dir: Path):
    app = create_serving_app(
        {"with_fk": str(with_fk_db)},
        static_dir=static_dir,
    )
    async with app.router.lifespan_context(app):
        yield app


@pytest.fixture
async def serving_client_no_ui(with_fk_db: Path):
    app = create_serving_app({"with_fk": str(with_fk_db)}, static_dir=Path("/nonexistent"))
    async with app.router.lifespan_context(app):
        yield app


@pytest.mark.asyncio
async def test_root_serves_index_html(serving_client) -> None:
    transport = ASGITransport(app=serving_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/")
        assert resp.status_code == 200
        assert "text/html" in resp.headers["content-type"]
        assert "ui" in resp.text


@pytest.mark.asyncio
async def test_spa_fallback_for_client_routes(serving_client) -> None:
    transport = ASGITransport(app=serving_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/schema/goals")
        assert resp.status_code == 200
        assert "text/html" in resp.headers["content-type"]
        assert "ui" in resp.text


@pytest.mark.asyncio
async def test_static_asset_served(serving_client) -> None:
    transport = ASGITransport(app=serving_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/assets/app.js")
        assert resp.status_code == 200
        assert "console.log" in resp.text


@pytest.mark.asyncio
async def test_api_health_via_api_prefix(serving_client, with_fk_db: Path) -> None:
    transport = ASGITransport(app=serving_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["default_db_id"] == "with_fk"
        assert Path(data["databases"][0]["db_path"]) == with_fk_db.resolve()


@pytest.mark.asyncio
async def test_api_schema_version_via_api_prefix(serving_client) -> None:
    transport = ASGITransport(app=serving_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/schema-version", params={"db_id": "with_fk"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["db_id"] == "with_fk"
        assert len(data["version"]) == 64


@pytest.mark.asyncio
async def test_root_without_ui_returns_build_hint(serving_client_no_ui) -> None:
    transport = ASGITransport(app=serving_client_no_ui)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/")
        assert resp.status_code == 503
        assert resp.json()["message"] == BUILD_WEB_ASSETS_HINT
        assert resp.json()["api_prefix"] == "/api"


@pytest.mark.asyncio
async def test_api_still_available_without_ui(serving_client_no_ui) -> None:
    transport = ASGITransport(app=serving_client_no_ui)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"
