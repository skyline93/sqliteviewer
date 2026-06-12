import { beforeEach, describe, expect, it, vi } from "vitest";

const refreshSchema = vi.hoisted(() => vi.fn().mockResolvedValue(undefined));

vi.mock("@/api/client", () => ({
  api: {
    query: vi.fn(),
  },
  ApiClientError: class ApiClientError extends Error {
    constructor(
      public code: string,
      message: string,
    ) {
      super(message);
    }
  },
}));

vi.mock("@/stores/dbStore", () => ({
  useDbStore: {
    getState: () => ({
      refreshSchema,
    }),
  },
}));

import { api } from "@/api/client";
import { useInspectorStore } from "@/stores/inspectorStore";

describe("inspectorStore mutations", () => {
  beforeEach(() => {
    useInspectorStore.getState().reset();
    vi.mocked(api.query).mockReset();
    refreshSchema.mockClear();
  });

  it("stores mutation response", async () => {
    vi.mocked(api.query).mockResolvedValue({
      kind: "mutation",
      rows_affected: 1,
      row_count: 0,
      truncated: false,
      execution_ms: 2,
    });

    useInspectorStore.setState({ sql: "UPDATE goals SET status = 'done'" });
    await useInspectorStore.getState().runQuery();

    const state = useInspectorStore.getState();
    expect(state.result?.kind).toBe("mutation");
    expect(state.error).toBeNull();
  });

  it("refreshes schema after DDL mutation", async () => {
    vi.mocked(api.query).mockResolvedValue({
      kind: "mutation",
      rows_affected: 0,
      row_count: 0,
      truncated: false,
      execution_ms: 1,
    });

    useInspectorStore.setState({ sql: "CREATE TABLE notes (id INTEGER PRIMARY KEY)" });
    await useInspectorStore.getState().runQuery();

    expect(refreshSchema).toHaveBeenCalled();
  });

  it("does not refresh schema after DML mutation", async () => {
    vi.mocked(api.query).mockResolvedValue({
      kind: "mutation",
      rows_affected: 1,
      row_count: 0,
      truncated: false,
      execution_ms: 1,
    });

    useInspectorStore.setState({ sql: "INSERT INTO goals VALUES ('a', 'b', 'c')" });
    await useInspectorStore.getState().runQuery();

    expect(refreshSchema).not.toHaveBeenCalled();
  });
});
