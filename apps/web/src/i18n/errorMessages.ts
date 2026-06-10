import i18n from "@/i18n";

const ERROR_KEY_MAP: Record<string, string> = {
  database_not_found: "errors.databaseNotFound",
  database_locked: "errors.databaseLocked",
  database_corrupt: "errors.databaseCorrupt",
  database_error: "errors.unknown",
  invalid_sql: "errors.readOnlySqlOnly",
  invalid_identifier: "errors.invalidIdentifier",
  table_not_found: "errors.tableNotFound",
  no_database_selected: "errors.noDatabaseSelected",
  connection_failed: "errors.connectionFailed",
  sql_empty: "errors.sqlEmpty",
};

const MESSAGE_KEY_MAP: Record<string, string> = {
  "Table not found": "errors.tableNotFound",
  "No active database selected": "errors.noDatabaseSelected",
};

export function translateError(
  code?: string | null,
  fallback?: string | null,
  interpolation?: Record<string, string>,
): string {
  if (code && ERROR_KEY_MAP[code]) {
    return i18n.t(ERROR_KEY_MAP[code], interpolation);
  }
  if (fallback && MESSAGE_KEY_MAP[fallback]) {
    return i18n.t(MESSAGE_KEY_MAP[fallback], interpolation);
  }
  if (fallback && fallback.startsWith("invalid_table_name:")) {
    const name = fallback.replace(/^invalid_table_name:/, "");
    return i18n.t("errors.invalidTableName", { name });
  }
  if (fallback && fallback.startsWith("Invalid table name:")) {
    const name = fallback.replace(/^Invalid table name:\s*/, "");
    return i18n.t("errors.invalidTableName", { name });
  }
  if (fallback) {
    return fallback;
  }
  return i18n.t("errors.unknown");
}
