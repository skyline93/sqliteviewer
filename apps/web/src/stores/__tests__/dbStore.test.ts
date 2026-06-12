import { beforeEach, describe, expect, it, vi } from "vitest";
import { api, setActiveDbId } from "@/api/client";
import { useDbStore } from "@/stores/dbStore";
import { useInspectorStore } from "@/stores/inspectorStore";
import type { HealthResponse } from "@sqliteviewer/api-types";

vi.mock("@/api/client", async () => {
  const actual = await vi.importActual<typeof import("@/api/client")>("@/api/client");
  return {
    ...actual,
    api: {
      health: vi.fn(),
      tables: vi.fn(),
      erDiagram: vi.fn(),
      schema: vi.fn(),
      schemaVersion: vi.fn(),
      query: vi.fn(),
    },
    setActiveDbId: vi.fn(),
  };
});

const mockHealth: HealthResponse = {
  status: "ok",
  readonly: false,
  default_db_id: "shop",
  databases: [
    { id: "shop", db_path: "/data/sample_shop.db" },
    { id: "goals", db_path: "/data/goals.db" },
  ],
};

const emptyErDiagram = {
  tables: [],
  nodes: [],
  edges: [],
  stats: { table_count: 0, relationship_count: 0, isolated_tables: [] },
};

function mockSchemaVersion(version = "abc123") {
  vi.mocked(api.schemaVersion).mockResolvedValue({ db_id: "shop", version });
}

describe("dbStore", () => {
  beforeEach(() => {
    localStorage.clear();
    useDbStore.setState({
      health: null,
      activeDbId: null,
      tables: [],
      erDiagram: null,
      selectedTable: null,
      schemaDetail: null,
      schemaVersion: null,
      loading: false,
      error: null,
      errorCode: null,
    });
    useInspectorStore.setState({
      sql: "SELECT 1",
      activeTable: "users",
      result: null,
      loading: false,
      error: null,
      defaultLimit: 1000,
    });
    vi.clearAllMocks();
    mockSchemaVersion();
  });

  it("initialize sets activeDbId from default_db_id", async () => {
    vi.mocked(api.health).mockResolvedValue(mockHealth);
    vi.mocked(api.tables).mockResolvedValue({ tables: [{ name: "orders", type: "table", hidden: false }] });
    vi.mocked(api.erDiagram).mockResolvedValue(emptyErDiagram);

    await useDbStore.getState().initialize();

    expect(setActiveDbId).toHaveBeenCalledWith("shop");
    expect(useDbStore.getState().activeDbId).toBe("shop");
    expect(useDbStore.getState().tables).toHaveLength(1);
    expect(useDbStore.getState().schemaVersion).toBe("abc123");
  });

  it("initialize prefers stored activeDbId when valid", async () => {
    localStorage.setItem("sqliteviewer:activeDbId", "goals");
    vi.mocked(api.health).mockResolvedValue(mockHealth);
    vi.mocked(api.tables).mockResolvedValue({ tables: [] });
    vi.mocked(api.erDiagram).mockResolvedValue(emptyErDiagram);
    vi.mocked(api.schemaVersion).mockResolvedValue({ db_id: "goals", version: "goals-v1" });

    await useDbStore.getState().initialize();

    expect(setActiveDbId).toHaveBeenCalledWith("goals");
    expect(useDbStore.getState().activeDbId).toBe("goals");
  });

  it("switchDatabase updates activeDbId and resets inspector state", async () => {
    useDbStore.setState({ health: mockHealth, activeDbId: "shop" });
    vi.mocked(api.tables).mockResolvedValue({ tables: [{ name: "goals", type: "table", hidden: false }] });
    vi.mocked(api.erDiagram).mockResolvedValue({
      tables: [{ name: "goals", type: "table", hidden: false }],
      nodes: [],
      edges: [],
      stats: { table_count: 1, relationship_count: 0, isolated_tables: [] },
    });
    vi.mocked(api.schemaVersion).mockResolvedValue({ db_id: "goals", version: "goals-v2" });

    await useDbStore.getState().switchDatabase("goals");

    expect(setActiveDbId).toHaveBeenCalledWith("goals");
    expect(useDbStore.getState().activeDbId).toBe("goals");
    expect(localStorage.getItem("sqliteviewer:activeDbId")).toBe("goals");
    expect(useInspectorStore.getState().sql).toBe("");
    expect(useInspectorStore.getState().activeTable).toBeNull();
    expect(useDbStore.getState().schemaVersion).toBe("goals-v2");
  });

  it("refreshSchema updates tables and erDiagram", async () => {
    useDbStore.setState({
      health: mockHealth,
      activeDbId: "shop",
      tables: [{ name: "orders", type: "table", hidden: false }],
      erDiagram: emptyErDiagram,
      schemaVersion: "old-version",
    });
    vi.mocked(api.tables).mockResolvedValue({
      tables: [
        { name: "orders", type: "table", hidden: false },
        { name: "customers", type: "table", hidden: false },
      ],
    });
    vi.mocked(api.erDiagram).mockResolvedValue({
      ...emptyErDiagram,
      stats: { table_count: 2, relationship_count: 0, isolated_tables: [] },
    });

    await useDbStore.getState().refreshSchema("new-version");

    expect(useDbStore.getState().tables).toHaveLength(2);
    expect(useDbStore.getState().schemaVersion).toBe("new-version");
    expect(api.schemaVersion).not.toHaveBeenCalled();
  });

  it("refreshSchema clears selection when selected table is removed", async () => {
    useDbStore.setState({
      health: mockHealth,
      activeDbId: "shop",
      selectedTable: "removed_table",
      schemaDetail: {
        name: "removed_table",
        type: "table",
        columns: [],
        primary_key_columns: [],
        foreign_keys: [],
        indexes: [],
      },
    });
    vi.mocked(api.tables).mockResolvedValue({ tables: [{ name: "orders", type: "table", hidden: false }] });
    vi.mocked(api.erDiagram).mockResolvedValue(emptyErDiagram);

    await useDbStore.getState().refreshSchema("new-version");

    expect(useDbStore.getState().selectedTable).toBeNull();
    expect(useDbStore.getState().schemaDetail).toBeNull();
    expect(useInspectorStore.getState().activeTable).toBeNull();
    expect(api.schema).not.toHaveBeenCalled();
  });

  it("refreshSchema reloads schemaDetail for selected table", async () => {
    useDbStore.setState({
      health: mockHealth,
      activeDbId: "shop",
      selectedTable: "orders",
    });
    vi.mocked(api.tables).mockResolvedValue({ tables: [{ name: "orders", type: "table", hidden: false }] });
    vi.mocked(api.erDiagram).mockResolvedValue(emptyErDiagram);
    vi.mocked(api.schema).mockResolvedValue({
      name: "orders",
      type: "table",
      columns: [{ name: "id", type: "INTEGER", primary_key: true, not_null: true, default: null }],
      primary_key_columns: ["id"],
      foreign_keys: [],
      indexes: [],
    });

    await useDbStore.getState().refreshSchema("updated-version");

    expect(api.schema).toHaveBeenCalledWith("orders");
    expect(useDbStore.getState().schemaDetail?.columns).toHaveLength(1);
  });
});
