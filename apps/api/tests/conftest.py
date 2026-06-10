from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest


@pytest.fixture
def with_fk_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "with_fk.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE goals (
            goal_id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            status TEXT NOT NULL
        );

        CREATE TABLE goal_claims (
            claim_id TEXT PRIMARY KEY,
            goal_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            claim_type TEXT NOT NULL,
            FOREIGN KEY(goal_id) REFERENCES goals(goal_id)
        );

        CREATE TABLE goal_criteria (
            criterion_id TEXT PRIMARY KEY,
            goal_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            text TEXT NOT NULL,
            FOREIGN KEY(goal_id) REFERENCES goals(goal_id)
        );

        CREATE TABLE goal_evidence (
            evidence_id TEXT PRIMARY KEY,
            goal_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            evidence_type TEXT NOT NULL,
            FOREIGN KEY(goal_id) REFERENCES goals(goal_id)
        );

        CREATE TABLE goal_audits (
            audit_id TEXT PRIMARY KEY,
            goal_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            audit_type TEXT NOT NULL,
            FOREIGN KEY(goal_id) REFERENCES goals(goal_id)
        );
        """
    )
    conn.commit()
    conn.close()
    return db_path


@pytest.fixture
def no_fk_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "no_fk.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE sessions (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL DEFAULT '',
            started_at REAL NOT NULL
        );

        CREATE TABLE messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp REAL NOT NULL
        );

        CREATE INDEX idx_messages_session ON messages(session_id);
        """
    )
    conn.commit()
    conn.close()
    return db_path


@pytest.fixture
def single_table_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "single_table.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE jobs (
            job_id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            status TEXT NOT NULL,
            content TEXT NOT NULL
        );
        """
    )
    conn.commit()
    conn.close()
    return db_path


@pytest.fixture
def composite_fk_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "composite_fk.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE parent (
            a TEXT NOT NULL,
            b TEXT NOT NULL,
            PRIMARY KEY (a, b)
        );

        CREATE TABLE child (
            id INTEGER PRIMARY KEY,
            a TEXT NOT NULL,
            b TEXT NOT NULL,
            FOREIGN KEY (a, b) REFERENCES parent(a, b)
        );
        """
    )
    conn.commit()
    conn.close()
    return db_path


@pytest.fixture
def virtual_table_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "virtual.db"
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE documents (
            id INTEGER PRIMARY KEY,
            content TEXT NOT NULL
        );

        CREATE VIRTUAL TABLE documents_fts USING fts5(content, content=documents, content_rowid=id);
        """
    )
    conn.commit()
    conn.close()
    return db_path
