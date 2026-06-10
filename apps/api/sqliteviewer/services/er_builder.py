from __future__ import annotations

from sqliteviewer.schemas.models import (
    ERDiagramResponse,
    EREdge,
    EREdgeData,
    ERNode,
    ERNodeColumn,
    ERNodeData,
    ERStats,
    TableSchema,
    TableSummary,
)


def build_er_diagram(
    summaries: list[TableSummary],
    schemas: dict[str, TableSchema],
) -> ERDiagramResponse:
    visible_summaries = [s for s in summaries if not s.hidden]
    nodes: list[ERNode] = []
    edges: list[EREdge] = []
    connected: set[str] = set()

    for summary in visible_summaries:
        schema = schemas[summary.name]
        node_columns: list[ERNodeColumn] = []
        for col in schema.columns:
            fk_target = None
            is_fk = col.foreign_key is not None
            if col.foreign_key:
                fk_target = {
                    "table": col.foreign_key.referenced_table,
                    "column": col.foreign_key.referenced_column,
                }
            node_columns.append(
                ERNodeColumn(
                    name=col.name,
                    type=col.type,
                    isPrimaryKey=col.primary_key,
                    isForeignKey=is_fk,
                    fkTarget=fk_target,
                )
            )
        nodes.append(
            ERNode(
                id=summary.name,
                data=ERNodeData(tableName=summary.name, columns=node_columns),
            )
        )

    seen_edge_ids: set[str] = set()
    for summary in visible_summaries:
        schema = schemas[summary.name]
        for fk in schema.foreign_keys:
            from_label = ",".join(fk.columns)
            to_label = ",".join(fk.referenced_columns)
            edge_id = f"{summary.name}.{from_label}->{fk.referenced_table}.{to_label}"
            if edge_id in seen_edge_ids:
                continue
            seen_edge_ids.add(edge_id)

            source_handle = fk.columns[0] if len(fk.columns) == 1 else None
            target_handle = (
                fk.referenced_columns[0] if len(fk.referenced_columns) == 1 else None
            )
            label = (
                f"{from_label} → {to_label}"
                if len(fk.columns) == 1
                else f"{from_label} → {to_label}"
            )

            edges.append(
                EREdge(
                    id=edge_id,
                    source=summary.name,
                    target=fk.referenced_table,
                    sourceHandle=source_handle,
                    targetHandle=target_handle,
                    data=EREdgeData(
                        label=label,
                        fromColumns=fk.columns,
                        toColumns=fk.referenced_columns,
                        onDelete=fk.on_delete,
                        onUpdate=fk.on_update,
                    ),
                )
            )
            connected.add(summary.name)
            connected.add(fk.referenced_table)

    all_table_names = {s.name for s in visible_summaries}
    isolated = sorted(all_table_names - connected)

    return ERDiagramResponse(
        tables=visible_summaries,
        nodes=nodes,
        edges=edges,
        stats=ERStats(
            table_count=len(visible_summaries),
            relationship_count=len(edges),
            isolated_tables=isolated,
        ),
    )
