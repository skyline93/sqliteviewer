from __future__ import annotations

import asyncio
import sqlite3
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from sqliteviewer.api.app import create_app
from sqliteviewer.services.introspect import open_readonly
from sqliteviewer.services.schema_events import SchemaEventBus, SchemaMonitor
from sqliteviewer.services.schema_version import compute_schema_fingerprint


@pytest.fixture
async def schema_app(with_fk_db: Path):
    app = create_app({"with_fk": str(with_fk_db)})
    async with app.router.lifespan_context(app):
        yield app


@pytest.mark.asyncio
async def test_compute_schema_fingerprint_is_stable(with_fk_db: Path) -> None:
    db = await open_readonly(str(with_fk_db))
    try:
        first = await compute_schema_fingerprint(db)
        second = await compute_schema_fingerprint(db)
    finally:
        await db.close()

    assert first == second
    assert len(first) == 64


@pytest.mark.asyncio
async def test_compute_schema_fingerprint_changes_after_ddl(with_fk_db: Path) -> None:
    db = await open_readonly(str(with_fk_db))
    try:
        before = await compute_schema_fingerprint(db)
    finally:
        await db.close()

    conn = sqlite3.connect(with_fk_db)
    conn.execute("ALTER TABLE goals ADD COLUMN note TEXT")
    conn.commit()
    conn.close()

    db = await open_readonly(str(with_fk_db))
    try:
        after = await compute_schema_fingerprint(db)
    finally:
        await db.close()

    assert before != after


@pytest.mark.asyncio
async def test_schema_version_endpoint(schema_app, with_fk_db: Path) -> None:
    transport = ASGITransport(app=schema_app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/schema-version", params={"db_id": "with_fk"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["db_id"] == "with_fk"
        assert len(data["version"]) == 64


@pytest.mark.asyncio
async def test_schema_version_unknown_db(schema_app) -> None:
    transport = ASGITransport(app=schema_app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/schema-version", params={"db_id": "missing"})
        assert resp.status_code == 404


@pytest.mark.asyncio
async def test_schema_monitor_publishes_on_change(with_fk_db: Path) -> None:
    bus = SchemaEventBus()
    monitor = SchemaMonitor({"with_fk": str(with_fk_db)}, bus, interval_sec=0.05)
    await monitor.refresh_version("with_fk", str(with_fk_db))

    queue = bus.subscribe("with_fk")
    before = monitor.get_version("with_fk")

    conn = sqlite3.connect(with_fk_db)
    conn.execute("ALTER TABLE goal_claims ADD COLUMN extra TEXT")
    conn.commit()
    conn.close()

    await monitor.refresh_version("with_fk", str(with_fk_db))
    after = monitor.get_version("with_fk")
    assert before != after

    published = await asyncio.wait_for(queue.get(), timeout=1.0)
    assert published == after


@pytest.mark.asyncio
async def test_schema_events_bus_notifies_subscribers(
    schema_app, with_fk_db: Path
) -> None:
    bus: SchemaEventBus = schema_app.state.schema_bus
    monitor: SchemaMonitor = schema_app.state.schema_monitor

    received: list[str] = []

    async def collect() -> None:
        async for version in bus.listen("with_fk"):
            received.append(version)
            return

    listen_task = asyncio.create_task(collect())
    await asyncio.sleep(0.05)

    conn = sqlite3.connect(with_fk_db)
    conn.execute("ALTER TABLE goal_audits ADD COLUMN reviewer TEXT")
    conn.commit()
    conn.close()

    await monitor.refresh_version("with_fk", str(with_fk_db))
    await asyncio.wait_for(listen_task, timeout=1.0)

    assert len(received) == 1
    assert received[0] == monitor.get_version("with_fk")
