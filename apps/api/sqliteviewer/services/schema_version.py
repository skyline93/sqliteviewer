from __future__ import annotations

import hashlib

import aiosqlite

_SCHEMA_MASTER_QUERY = """
SELECT name, type, COALESCE(sql, '')
FROM sqlite_master
WHERE type IN ('table', 'view', 'index', 'trigger')
  AND name NOT LIKE 'sqlite_%'
ORDER BY name, type
"""


async def compute_schema_fingerprint(db: aiosqlite.Connection) -> str:
    """Return a stable SHA-256 hex digest of schema-defining sqlite_master rows."""
    async with db.execute(_SCHEMA_MASTER_QUERY) as cursor:
        rows = await cursor.fetchall()
    payload = "\n".join(f"{name}|{type}|{sql}" for name, type, sql in rows)
    return hashlib.sha256(payload.encode()).hexdigest()
