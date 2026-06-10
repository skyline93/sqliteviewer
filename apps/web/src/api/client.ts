import type {
  ERDiagramResponse,
  HealthResponse,
  QueryRequest,
  QueryResponse,
  SchemaVersionResponse,
  TableSchema,
  TablesResponse,
} from "@sqliteviewer/api-types";

const API_BASE = import.meta.env.VITE_API_URL ?? "/api";

let activeDbId: string | null = null;

export function setActiveDbId(id: string): void {
  activeDbId = id;
}

export function getActiveDbId(): string | null {
  return activeDbId;
}

function requireDbId(): string {
  if (!activeDbId) {
    throw new ApiClientError("no_database_selected", 400, "no_database_selected");
  }
  return activeDbId;
}

function withDbId(path: string): string {
  const separator = path.includes("?") ? "&" : "?";
  return `${path}${separator}db_id=${encodeURIComponent(requireDbId())}`;
}

export class ApiClientError extends Error {
  constructor(
    message: string,
    public status: number,
    public code?: string,
  ) {
    super(message);
    this.name = "ApiClientError";
  }
}

async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    let code: string | undefined;
    let message = response.statusText;
    try {
      const body = (await response.json()) as { error?: string; detail?: unknown };
      code = body.error;
      if (typeof body.detail === "string") {
        message = body.detail;
      } else if (
        body.detail &&
        typeof body.detail === "object" &&
        "error" in body.detail &&
        typeof (body.detail as { error?: string }).error === "string"
      ) {
        code = (body.detail as { error: string }).error;
        message = code;
      } else if (body.error) {
        message = body.error;
      }
    } catch {
      // ignore parse errors
    }
    throw new ApiClientError(message, response.status, code);
  }
  return (await response.json()) as T;
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    let code: string | undefined;
    let message = response.statusText;
    try {
      const json = (await response.json()) as { error?: string; detail?: unknown };
      code = json.error;
      if (typeof json.detail === "string") {
        message = json.detail;
      } else if (
        json.detail &&
        typeof json.detail === "object" &&
        "error" in json.detail &&
        typeof (json.detail as { error?: string }).error === "string"
      ) {
        code = (json.detail as { error: string }).error;
        message = code;
      } else if (json.error) {
        message = json.error;
      }
    } catch {
      // ignore parse errors
    }
    throw new ApiClientError(message, response.status, code);
  }
  return (await response.json()) as T;
}

export const api = {
  health: () => request<HealthResponse>("/health"),
  tables: (includeVirtual = false) =>
    request<TablesResponse>(
      withDbId(`/tables?include_virtual=${includeVirtual ? "true" : "false"}`),
    ),
  schema: (tableName: string) =>
    request<TableSchema>(
      withDbId(`/schema/${encodeURIComponent(tableName)}`),
    ),
  erDiagram: (includeVirtual = false) =>
    request<ERDiagramResponse>(
      withDbId(`/er-diagram?include_virtual=${includeVirtual ? "true" : "false"}`),
    ),
  schemaVersion: () => request<SchemaVersionResponse>(withDbId("/schema-version")),
  query: (payload: QueryRequest) => post<QueryResponse>(withDbId("/query"), payload),
};

export function createSchemaEventSource(dbId: string): EventSource {
  const url = `${API_BASE}/schema-events?db_id=${encodeURIComponent(dbId)}`;
  return new EventSource(url);
}
