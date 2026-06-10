import { create } from "zustand";
import { api, ApiClientError, setActiveDbId } from "@/api/client";
import { translateError } from "@/i18n/errorMessages";
import { useInspectorStore } from "@/stores/inspectorStore";
import type {
  ERDiagramResponse,
  HealthResponse,
  TableSchema,
  TableSummary,
} from "@sqliteviewer/api-types";

const ACTIVE_DB_STORAGE_KEY = "sqliteviewer:activeDbId";

interface DbState {
  health: HealthResponse | null;
  activeDbId: string | null;
  tables: TableSummary[];
  erDiagram: ERDiagramResponse | null;
  selectedTable: string | null;
  schemaDetail: TableSchema | null;
  schemaVersion: string | null;
  loading: boolean;
  error: string | null;
  errorCode: string | null;
  initialize: () => Promise<void>;
  refresh: () => Promise<void>;
  refreshSchema: (version?: string) => Promise<void>;
  switchDatabase: (dbId: string) => Promise<void>;
  selectTable: (name: string) => Promise<void>;
  clearSelection: () => void;
}

function errorMessage(err: unknown): { message: string; code: string | null } {
  if (err instanceof ApiClientError) {
    return {
      message: translateError(err.code, err.message),
      code: err.code ?? null,
    };
  }
  if (err instanceof Error) {
    return { message: translateError(null, err.message), code: null };
  }
  return { message: translateError(), code: null };
}

function resolveActiveDbId(health: HealthResponse): string {
  const stored = localStorage.getItem(ACTIVE_DB_STORAGE_KEY);
  if (stored && health.databases.some((db) => db.id === stored)) {
    return stored;
  }
  return health.default_db_id;
}

async function loadDatabaseData(): Promise<{
  tables: TableSummary[];
  erDiagram: ERDiagramResponse;
}> {
  const [tablesResp, erDiagram] = await Promise.all([
    api.tables(),
    api.erDiagram(),
  ]);
  return {
    tables: tablesResp.tables,
    erDiagram,
  };
}

export const useDbStore = create<DbState>((set, get) => ({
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

  initialize: async () => {
    set({ loading: true, error: null, errorCode: null });
    try {
      const health = await api.health();
      const activeDbId = resolveActiveDbId(health);
      setActiveDbId(activeDbId);
      localStorage.setItem(ACTIVE_DB_STORAGE_KEY, activeDbId);

      const [{ tables, erDiagram }, versionResp] = await Promise.all([
        loadDatabaseData(),
        api.schemaVersion(),
      ]);
      set({
        health,
        activeDbId,
        tables,
        erDiagram,
        schemaVersion: versionResp.version,
        loading: false,
      });
    } catch (err) {
      const { message, code } = errorMessage(err);
      set({ loading: false, error: message, errorCode: code });
    }
  },

  refresh: async () => {
    await get().initialize();
  },

  refreshSchema: async (version?: string) => {
    const { selectedTable, health } = get();
    if (!health) {
      return;
    }

    try {
      const [{ tables, erDiagram }, versionResp] = await Promise.all([
        loadDatabaseData(),
        version ? Promise.resolve({ db_id: get().activeDbId ?? "", version }) : api.schemaVersion(),
      ]);

      const nextVersion = version ?? versionResp.version;
      const tableExists = selectedTable
        ? tables.some((table) => table.name === selectedTable)
        : false;

      if (selectedTable && !tableExists) {
        get().clearSelection();
        useInspectorStore.getState().reset();
        set({ tables, erDiagram, schemaVersion: nextVersion });
        return;
      }

      if (selectedTable) {
        const schemaDetail = await api.schema(selectedTable);
        set({ tables, erDiagram, schemaDetail, schemaVersion: nextVersion });
        return;
      }

      set({ tables, erDiagram, schemaVersion: nextVersion });
    } catch (err) {
      const { message, code } = errorMessage(err);
      set({ error: message, errorCode: code });
    }
  },

  switchDatabase: async (dbId: string) => {
    const { health } = get();
    if (!health?.databases.some((db) => db.id === dbId)) {
      return;
    }

    set({ loading: true, error: null, errorCode: null });
    setActiveDbId(dbId);
    localStorage.setItem(ACTIVE_DB_STORAGE_KEY, dbId);
    get().clearSelection();
    useInspectorStore.getState().reset();

    try {
      const [{ tables, erDiagram }, versionResp] = await Promise.all([
        loadDatabaseData(),
        api.schemaVersion(),
      ]);
      set({
        activeDbId: dbId,
        tables,
        erDiagram,
        schemaVersion: versionResp.version,
        loading: false,
      });
    } catch (err) {
      const { message, code } = errorMessage(err);
      set({ loading: false, error: message, errorCode: code });
    }
  },

  selectTable: async (name: string) => {
    set({ selectedTable: name });
    try {
      const schemaDetail = await api.schema(name);
      set({ schemaDetail });
    } catch (err) {
      const { message, code } = errorMessage(err);
      set({ error: message, errorCode: code, schemaDetail: null });
    }
  },

  clearSelection: () => {
    set({ selectedTable: null, schemaDetail: null });
  },
}));
