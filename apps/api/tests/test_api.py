from __future__ import annotations

from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from sqliteviewer.api.app import create_app


@pytest.fixture
def with_fk_client(with_fk_db: Path) -> create_app:
    return create_app({"with_fk": str(with_fk_db)})


@pytest.fixture
def multi_db_client(with_fk_db: Path, single_table_db: Path) -> create_app:
    return create_app(
        {
            "with_fk": str(with_fk_db),
            "single_table": str(single_table_db),
        }
    )


@pytest.fixture
def readonly_fk_client(with_fk_db: Path) -> create_app:
    return create_app({"with_fk": str(with_fk_db)}, readonly=True)


@pytest.mark.asyncio
async def test_health(with_fk_client, with_fk_db: Path) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["readonly"] is False
        assert data["default_db_id"] == "with_fk"
        assert len(data["databases"]) == 1
        assert data["databases"][0]["id"] == "with_fk"
        assert Path(data["databases"][0]["db_path"]) == with_fk_db.resolve()


@pytest.mark.asyncio
async def test_health_readonly_mode(readonly_fk_client) -> None:
    transport = ASGITransport(app=readonly_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["readonly"] is True


@pytest.mark.asyncio
async def test_health_lists_multiple_databases(
    multi_db_client, with_fk_db: Path, single_table_db: Path
) -> None:
    transport = ASGITransport(app=multi_db_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["databases"]) == 2
        ids = {db["id"] for db in data["databases"]}
        assert ids == {"with_fk", "single_table"}
        paths = {db["db_path"] for db in data["databases"]}
        assert str(with_fk_db.resolve()) in paths
        assert str(single_table_db.resolve()) in paths


@pytest.mark.asyncio
async def test_tables_endpoint(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/tables", params={"db_id": "with_fk"})
        assert resp.status_code == 200
        names = {t["name"] for t in resp.json()["tables"]}
        assert "goals" in names
        assert "goal_claims" in names


@pytest.mark.asyncio
async def test_tables_isolated_per_db(multi_db_client) -> None:
    transport = ASGITransport(app=multi_db_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        fk_resp = await client.get("/tables", params={"db_id": "with_fk"})
        single_resp = await client.get("/tables", params={"db_id": "single_table"})
        assert fk_resp.status_code == 200
        assert single_resp.status_code == 200
        fk_names = {t["name"] for t in fk_resp.json()["tables"]}
        single_names = {t["name"] for t in single_resp.json()["tables"]}
        assert "goals" in fk_names
        assert "jobs" in single_names
        assert fk_names != single_names


@pytest.mark.asyncio
async def test_schema_endpoint(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/schema/goal_claims", params={"db_id": "with_fk"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "goal_claims"
        fk_col = next(c for c in data["columns"] if c["name"] == "goal_id")
        assert fk_col["foreign_key"]["referenced_table"] == "goals"


@pytest.mark.asyncio
async def test_schema_not_found(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/schema/missing", params={"db_id": "with_fk"})
        assert resp.status_code == 404


@pytest.mark.asyncio
async def test_invalid_table_name_422(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/schema/bad-name", params={"db_id": "with_fk"})
        assert resp.status_code == 422


@pytest.mark.asyncio
async def test_er_diagram_endpoint(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/er-diagram", params={"db_id": "with_fk"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["stats"]["table_count"] == 5
        assert data["stats"]["relationship_count"] == 4
        assert len(data["nodes"]) == 5
        assert len(data["edges"]) == 4


@pytest.mark.asyncio
async def test_unknown_db_id_returns_404(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/tables", params={"db_id": "missing"})
        assert resp.status_code == 404
        assert resp.json()["detail"]["error"] == "database_not_found"


@pytest.mark.asyncio
async def test_database_file_not_found(tmp_path: Path) -> None:
    app = create_app({"missing": str(tmp_path / "missing.db")})
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/tables", params={"db_id": "missing"})
        assert resp.status_code == 503
        assert resp.json()["error"] == "database_not_found"
