from __future__ import annotations

from pathlib import Path

import pytest

from sqliteviewer.services.er_builder import build_er_diagram
from sqliteviewer.services.introspect import get_all_schemas, list_tables, open_readonly


@pytest.mark.asyncio
async def test_er_diagram_edges_match_fk_list(with_fk_db: Path) -> None:
    db = await open_readonly(str(with_fk_db))
    try:
        summaries = await list_tables(db)
        schemas = await get_all_schemas(db)
        diagram = build_er_diagram(summaries, schemas)
        assert diagram.stats.relationship_count == 4
        edge_pairs = {(e.source, e.target) for e in diagram.edges}
        assert ("goal_claims", "goals") in edge_pairs
        assert ("goal_criteria", "goals") in edge_pairs
        assert ("goal_evidence", "goals") in edge_pairs
        assert ("goal_audits", "goals") in edge_pairs
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_composite_foreign_key_single_edge(composite_fk_db: Path) -> None:
    db = await open_readonly(str(composite_fk_db))
    try:
        summaries = await list_tables(db)
        schemas = await get_all_schemas(db)
        diagram = build_er_diagram(summaries, schemas)
        assert diagram.stats.relationship_count == 1
        edge = diagram.edges[0]
        assert edge.data.fromColumns == ["a", "b"]
        assert edge.data.toColumns == ["a", "b"]
        assert edge.source == "child"
        assert edge.target == "parent"
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_isolated_tables_in_stats(single_table_db: Path) -> None:
    db = await open_readonly(str(single_table_db))
    try:
        summaries = await list_tables(db)
        schemas = await get_all_schemas(db)
        diagram = build_er_diagram(summaries, schemas)
        assert diagram.stats.table_count == 1
        assert diagram.stats.relationship_count == 0
        assert diagram.stats.isolated_tables == ["jobs"]
    finally:
        await db.close()


@pytest.mark.asyncio
async def test_er_node_columns_have_fk_flags(with_fk_db: Path) -> None:
    db = await open_readonly(str(with_fk_db))
    try:
        summaries = await list_tables(db)
        schemas = await get_all_schemas(db)
        diagram = build_er_diagram(summaries, schemas)
        claims_node = next(n for n in diagram.nodes if n.id == "goal_claims")
        goal_col = next(c for c in claims_node.data.columns if c.name == "goal_id")
        assert goal_col.isForeignKey is True
        assert goal_col.fkTarget == {"table": "goals", "column": "goal_id"}
    finally:
        await db.close()
