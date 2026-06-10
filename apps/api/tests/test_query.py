from __future__ import annotations

from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from sqliteviewer.api.app import create_app


@pytest.fixture
def with_fk_client(with_fk_db: Path):
    return create_app({"with_fk": str(with_fk_db)})


@pytest.fixture
def no_fk_client(no_fk_db: Path):
    return create_app({"no_fk": str(no_fk_db)})


async def _post_query(
    client: AsyncClient, sql: str, limit: int = 1000, db_id: str = "with_fk"
):
    return await client.post(
        "/query",
        params={"db_id": db_id},
        json={"sql": sql, "limit": limit},
    )


@pytest.mark.asyncio
async def test_query_select_returns_columns_and_rows(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(client, "SELECT goal_id, status FROM goals LIMIT 5")
        assert resp.status_code == 200
        data = resp.json()
        assert data["columns"] == ["goal_id", "status"]
        assert data["row_count"] >= 0
        assert data["truncated"] is False
        assert isinstance(data["execution_ms"], float)


@pytest.mark.asyncio
async def test_query_with_cte(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "WITH g AS (SELECT goal_id FROM goals) SELECT goal_id FROM g",
        )
        assert resp.status_code == 200
        assert resp.json()["columns"] == ["goal_id"]


@pytest.mark.asyncio
async def test_query_rejects_insert(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "INSERT INTO goals (goal_id, session_id, status) VALUES ('x', 'y', 'z')",
        )
        assert resp.status_code == 422
        assert resp.json()["detail"]["error"] == "invalid_sql"


@pytest.mark.asyncio
async def test_query_rejects_drop(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(client, "DROP TABLE goals")
        assert resp.status_code == 422


@pytest.mark.asyncio
async def test_query_rejects_multiple_statements(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "SELECT 1; SELECT 2",
        )
        assert resp.status_code == 422


@pytest.mark.asyncio
async def test_query_truncates_over_limit(no_fk_client, no_fk_db: Path) -> None:
    import sqlite3

    conn = sqlite3.connect(no_fk_db)
    for i in range(10):
        conn.execute(
            "INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
            ("s1", "user", f"msg{i}", float(i)),
        )
    conn.commit()
    conn.close()

    transport = ASGITransport(app=no_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "SELECT id FROM messages ORDER BY id",
            limit=5,
            db_id="no_fk",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["row_count"] == 5
        assert data["truncated"] is True


@pytest.mark.asyncio
async def test_query_empty_result_set(with_fk_client) -> None:
    transport = ASGITransport(app=with_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "SELECT goal_id FROM goals WHERE 1 = 0",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["columns"] == ["goal_id"]
        assert data["rows"] == []
        assert data["row_count"] == 0
