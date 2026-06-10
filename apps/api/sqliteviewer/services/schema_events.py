from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from sqliteviewer.services.introspect import open_readonly
from sqliteviewer.services.schema_version import compute_schema_fingerprint

SCHEMA_POLL_INTERVAL_SEC = 2.0


class SchemaEventBus:
    """In-memory pub/sub for schema change notifications keyed by db_id."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[asyncio.Queue[str]]] = {}

    def subscribe(self, db_id: str) -> asyncio.Queue[str]:
        queue: asyncio.Queue[str] = asyncio.Queue()
        self._subscribers.setdefault(db_id, []).append(queue)
        return queue

    def unsubscribe(self, db_id: str, queue: asyncio.Queue[str]) -> None:
        subscribers = self._subscribers.get(db_id, [])
        if queue in subscribers:
            subscribers.remove(queue)
        if not subscribers:
            self._subscribers.pop(db_id, None)

    def publish(self, db_id: str, version: str) -> None:
        for queue in self._subscribers.get(db_id, []):
            queue.put_nowait(version)

    async def listen(self, db_id: str) -> AsyncIterator[str]:
        queue = self.subscribe(db_id)
        try:
            while True:
                yield await queue.get()
        finally:
            self.unsubscribe(db_id, queue)


class SchemaMonitor:
    """Background task that detects schema fingerprint changes and publishes events."""

    def __init__(
        self,
        databases: dict[str, str],
        bus: SchemaEventBus,
        *,
        interval_sec: float = SCHEMA_POLL_INTERVAL_SEC,
    ) -> None:
        self._databases = databases
        self._bus = bus
        self._interval_sec = interval_sec
        self._versions: dict[str, str] = {}

    @property
    def versions(self) -> dict[str, str]:
        return dict(self._versions)

    def get_version(self, db_id: str) -> str | None:
        return self._versions.get(db_id)

    async def refresh_version(self, db_id: str, db_path: str) -> str | None:
        db = await open_readonly(db_path)
        try:
            version = await compute_schema_fingerprint(db)
        finally:
            await db.close()

        previous = self._versions.get(db_id)
        self._versions[db_id] = version
        if previous is not None and previous != version:
            self._bus.publish(db_id, version)
        return version

    async def run(self) -> None:
        while True:
            for db_id, db_path in self._databases.items():
                try:
                    await self.refresh_version(db_id, db_path)
                except Exception:
                    continue
            await asyncio.sleep(self._interval_sec)
