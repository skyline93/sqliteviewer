import type { components } from "./schema";

export type { components, paths, operations } from "./schema";

type Schemas = components["schemas"];

export type DatabaseInfo = Schemas["DatabaseInfo"];
export type HealthResponse = Schemas["HealthResponse"];
export type TableSummary = Schemas["TableSummary"];
export type TablesResponse = Schemas["TablesResponse"];
export type ForeignKeyRef = Schemas["ForeignKeyRef"];
export type ColumnSchema = Schemas["ColumnSchema"];
export type ForeignKeyConstraint = Schemas["ForeignKeyConstraint"];
export type IndexSchema = Schemas["IndexSchema"];
export type TableSchema = Schemas["TableSchema"];
export type ERNodeColumn = Schemas["ERNodeColumn"];
export type ERNodeData = Schemas["ERNodeData"];
export type ERNode = Schemas["ERNode"];
export type EREdgeData = Schemas["EREdgeData"];
export type EREdge = Schemas["EREdge"];
export type ERStats = Schemas["ERStats"];
export type ERDiagramResponse = Schemas["ERDiagramResponse"];
export type SchemaVersionResponse = Schemas["SchemaVersionResponse"];
export type QueryRequest = Schemas["QueryRequest"];
export type QueryResponse = Schemas["QueryResponse"];

export type ApiError = {
  error: string;
  message?: string;
};
