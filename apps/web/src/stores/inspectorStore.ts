import { create } from "zustand";
import { api, ApiClientError } from "@/api/client";
import { translateError } from "@/i18n/errorMessages";
import type { QueryResponse } from "@sqliteviewer/api-types";

const IDENTIFIER_RE = /^[A-Za-z_][A-Za-z0-9_]*$/;
const DDL_START = new Set(["CREATE", "ALTER", "DROP"]);

function quoteIdentifier(name: string): string {
  if (!IDENTIFIER_RE.test(name)) {
    throw new Error(`invalid_table_name:${name}`);
  }
  return `"${name.replace(/"/g, '""')}"`;
}

export function defaultTableSql(tableName: string): string {
  return `select * from ${quoteIdentifier(tableName)} limit 100;`;
}

function isDdlMutation(sql: string, result: QueryResponse): boolean {
  if (result.kind !== "mutation") {
    return false;
  }
  const firstToken = sql.trim().split(/\s+/, 1)[0]?.toUpperCase() ?? "";
  return DDL_START.has(firstToken);
}

interface InspectorState {
  sql: string;
  activeTable: string | null;
  result: QueryResponse | null;
  loading: boolean;
  error: string | null;
  defaultLimit: number;
  setSql: (sql: string) => void;
  openTable: (name: string) => Promise<void>;
  runQuery: () => Promise<void>;
  clearResult: () => void;
  reset: () => void;
}

function queryErrorMessage(err: unknown): string {
  if (err instanceof ApiClientError) {
    return translateError(err.code, err.message);
  }
  if (err instanceof Error) {
    if (err.message.startsWith("invalid_table_name:")) {
      return translateError(null, err.message);
    }
    return translateError(null, err.message);
  }
  return translateError();
}

export const useInspectorStore = create<InspectorState>((set, get) => ({
  sql: "",
  activeTable: null,
  result: null,
  loading: false,
  error: null,
  defaultLimit: 1000,

  setSql: (sql: string) => set({ sql }),

  openTable: async (name: string) => {
    const sql = defaultTableSql(name);
    set({ activeTable: name, sql, error: null, result: null });
    await get().runQuery();
  },

  runQuery: async () => {
    const { sql, defaultLimit } = get();
    if (!sql.trim()) {
      set({ error: translateError("sql_empty"), result: null });
      return;
    }
    set({ loading: true, error: null });
    try {
      const result = await api.query({ sql, limit: defaultLimit });
      set({ result, loading: false });
      if (isDdlMutation(sql, result)) {
        const { useDbStore } = await import("@/stores/dbStore");
        await useDbStore.getState().refreshSchema();
      }
    } catch (err) {
      set({ error: queryErrorMessage(err), result: null, loading: false });
    }
  },

  clearResult: () => set({ result: null, error: null }),

  reset: () =>
    set({
      sql: "",
      activeTable: null,
      result: null,
      loading: false,
      error: null,
    }),
}));
