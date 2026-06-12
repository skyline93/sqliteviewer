from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class DatabaseInfo(BaseModel):
    id: str
    db_path: str


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    readonly: bool = True
    databases: list[DatabaseInfo]
    default_db_id: str


class TableSummary(BaseModel):
    name: str
    type: Literal["table", "view", "virtual"]
    hidden: bool = False


class TablesResponse(BaseModel):
    tables: list[TableSummary]


class ForeignKeyRef(BaseModel):
    referenced_table: str
    referenced_column: str
    on_delete: str
    on_update: str


class ColumnSchema(BaseModel):
    name: str
    type: str
    primary_key: bool = False
    not_null: bool = False
    default: Optional[Any] = None
    foreign_key: Optional[ForeignKeyRef] = None


class ForeignKeyConstraint(BaseModel):
    columns: list[str]
    referenced_table: str
    referenced_columns: list[str]
    on_delete: str
    on_update: str


class IndexSchema(BaseModel):
    name: str
    unique: bool
    columns: list[str]


class TableSchema(BaseModel):
    name: str
    type: Literal["table", "view", "virtual"]
    columns: list[ColumnSchema]
    primary_key_columns: list[str]
    foreign_keys: list[ForeignKeyConstraint]
    indexes: list[IndexSchema] = Field(default_factory=list)


class ERNodeColumn(BaseModel):
    name: str
    type: str
    isPrimaryKey: bool = False
    isForeignKey: bool = False
    fkTarget: Optional[dict[str, str]] = None


class ERNodeData(BaseModel):
    tableName: str
    columns: list[ERNodeColumn]


class ERNode(BaseModel):
    id: str
    type: Literal["tableNode"] = "tableNode"
    data: ERNodeData


class EREdgeData(BaseModel):
    label: Optional[str] = None
    fromColumns: list[str]
    toColumns: list[str]
    onDelete: str
    onUpdate: str


class EREdge(BaseModel):
    id: str
    source: str
    target: str
    sourceHandle: Optional[str] = None
    targetHandle: Optional[str] = None
    type: Literal["relationshipEdge"] = "relationshipEdge"
    data: EREdgeData


class ERStats(BaseModel):
    table_count: int
    relationship_count: int
    isolated_tables: list[str]


class ERDiagramResponse(BaseModel):
    tables: list[TableSummary]
    nodes: list[ERNode]
    edges: list[EREdge]
    stats: ERStats


class QueryRequest(BaseModel):
    sql: str
    limit: int = Field(default=1000, ge=1, le=5000)


class QueryResponse(BaseModel):
    kind: Literal["result_set", "mutation"]
    execution_ms: float
    columns: list[str] = Field(default_factory=list)
    rows: list[dict[str, Any]] = Field(default_factory=list)
    row_count: int = 0
    truncated: bool = False
    rows_affected: int | None = None
    last_insert_rowid: int | None = None


class SchemaVersionResponse(BaseModel):
    db_id: str
    version: str


class ErrorResponse(BaseModel):
    error: str
