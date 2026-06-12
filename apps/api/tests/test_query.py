from __future__ import annotations

from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from sqliteviewer.api.app import create_app


@pytest.fixture
def readonly_fk_client(with_fk_db: Path):
    return create_app({"with_fk": str(with_fk_db)}, readonly=True)


@pytest.fixture
def writable_fk_client(with_fk_db: Path):
    return create_app({"with_fk": str(with_fk_db)}, readonly=False)


@pytest.fixture
def writable_no_fk_client(no_fk_db: Path):
    return create_app({"no_fk": str(no_fk_db)}, readonly=False)


async def _post_query(
    client: AsyncClient, sql: str, limit: int = 1000, db_id: str = "with_fk"
):
    return await client.post(
        "/query",
        params={"db_id": db_id},
        json={"sql": sql, "limit": limit},
    )


@pytest.mark.asyncio
async def test_query_select_returns_columns_and_rows(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(client, "SELECT goal_id, status FROM goals LIMIT 5")
        assert resp.status_code == 200
        data = resp.json()
        assert data["kind"] == "result_set"
        assert data["columns"] == ["goal_id", "status"]
        assert data["row_count"] >= 0
        assert data["truncated"] is False
        assert isinstance(data["execution_ms"], float)


@pytest.mark.asyncio
async def test_query_with_cte(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "WITH g AS (SELECT goal_id FROM goals) SELECT goal_id FROM g",
        )
        assert resp.status_code == 200
        assert resp.json()["kind"] == "result_set"
        assert resp.json()["columns"] == ["goal_id"]


@pytest.mark.asyncio
async def test_query_rejects_insert_in_readonly_mode(readonly_fk_client) -> None:
    transport = ASGITransport(app=readonly_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "INSERT INTO goals (goal_id, session_id, status) VALUES ('x', 'y', 'z')",
        )
        assert resp.status_code == 422
        assert resp.json()["detail"]["error"] == "invalid_sql"


@pytest.mark.asyncio
async def test_query_rejects_drop_in_readonly_mode(readonly_fk_client) -> None:
    transport = ASGITransport(app=readonly_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(client, "DROP TABLE goals")
        assert resp.status_code == 422


@pytest.mark.asyncio
async def test_query_rejects_write_in_readonly_mode(readonly_fk_client) -> None:
    transport = ASGITransport(app=readonly_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "UPDATE goals SET status = 'done' WHERE goal_id = 'g1'",
        )
        assert resp.status_code == 422


@pytest.mark.asyncio
async def test_query_rejects_multiple_statements(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "SELECT 1; SELECT 2",
        )
        assert resp.status_code == 422


@pytest.mark.asyncio
async def test_query_truncates_over_limit(writable_no_fk_client, no_fk_db: Path) -> None:
    import sqlite3

    conn = sqlite3.connect(no_fk_db)
    for i in range(10):
        conn.execute(
            "INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
            ("s1", "user", f"msg{i}", float(i)),
        )
    conn.commit()
    conn.close()

    transport = ASGITransport(app=writable_no_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "SELECT id FROM messages ORDER BY id",
            limit=5,
            db_id="no_fk",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["kind"] == "result_set"
        assert data["row_count"] == 5
        assert data["truncated"] is True


@pytest.mark.asyncio
async def test_query_empty_result_set(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "SELECT goal_id FROM goals WHERE 1 = 0",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["kind"] == "result_set"
        assert data["columns"] == ["goal_id"]
        assert data["rows"] == []
        assert data["row_count"] == 0


@pytest.mark.asyncio
async def test_query_insert_returns_mutation(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "INSERT INTO goals (goal_id, session_id, status) VALUES ('g-new', 's1', 'open')",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["kind"] == "mutation"
        assert data["rows_affected"] == 1
        assert isinstance(data["execution_ms"], float)

        verify = await _post_query(
            client,
            "SELECT goal_id FROM goals WHERE goal_id = 'g-new'",
        )
        assert verify.json()["row_count"] == 1


@pytest.mark.asyncio
async def test_query_update_returns_mutation(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await _post_query(
            client,
            "INSERT INTO goals (goal_id, session_id, status) VALUES ('g-upd', 's1', 'open')",
        )
        resp = await _post_query(
            client,
            "UPDATE goals SET status = 'done' WHERE goal_id = 'g-upd'",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["kind"] == "mutation"
        assert data["rows_affected"] == 1


@pytest.mark.asyncio
async def test_query_delete_returns_mutation(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await _post_query(
            client,
            "INSERT INTO goals (goal_id, session_id, status) VALUES ('g-del', 's1', 'open')",
        )
        resp = await _post_query(
            client,
            "DELETE FROM goals WHERE goal_id = 'g-del'",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["kind"] == "mutation"
        assert data["rows_affected"] == 1


@pytest.mark.asyncio
async def test_query_replace_returns_mutation(writable_no_fk_client) -> None:
    transport = ASGITransport(app=writable_no_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "REPLACE INTO sessions (id, title, started_at) VALUES ('s1', 'Test', 1.0)",
            db_id="no_fk",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["kind"] == "mutation"
        assert data["rows_affected"] == 1


@pytest.mark.asyncio
async def test_query_create_table_ddl(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "CREATE TABLE scratch_notes (id INTEGER PRIMARY KEY, note TEXT NOT NULL)",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["kind"] == "mutation"


@pytest.mark.asyncio
async def test_query_alter_table_ddl(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "ALTER TABLE goals ADD COLUMN note TEXT",
        )
        assert resp.status_code == 200
        assert resp.json()["kind"] == "mutation"


@pytest.mark.asyncio
async def test_query_drop_table_ddl(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await _post_query(
            client,
            "CREATE TABLE drop_me (id INTEGER PRIMARY KEY)",
        )
        resp = await _post_query(client, "DROP TABLE drop_me")
        assert resp.status_code == 200
        assert resp.json()["kind"] == "mutation"


@pytest.mark.asyncio
async def test_query_rejects_attach_in_writable_mode(writable_fk_client) -> None:
    transport = ASGITransport(app=writable_fk_client)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await _post_query(
            client,
            "ATTACH DATABASE ':memory:' AS other",
        )
        assert resp.status_code == 422
