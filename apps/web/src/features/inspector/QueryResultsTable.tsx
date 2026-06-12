import { useTranslation } from "react-i18next";
import { ScrollArea, ScrollBar } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";
import type { QueryResponse } from "@sqliteviewer/api-types";

interface QueryResultsTableProps {
  result: QueryResponse | null;
  loading: boolean;
  error: string | null;
}

export function QueryResultsTable({ result, loading, error }: QueryResultsTableProps) {
  const { t } = useTranslation();

  function formatCell(value: unknown): string {
    if (value === null || value === undefined) {
      return t("query.nullValue");
    }
    if (typeof value === "object") {
      return JSON.stringify(value);
    }
    return String(value);
  }

  if (loading) {
    return (
      <div className="flex h-full flex-col gap-2 p-4">
        <Skeleton className="h-6 w-48" />
        <Skeleton className="h-full w-full" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex h-full items-center justify-center p-6 text-sm text-destructive">
        {error}
      </div>
    );
  }

  if (!result) {
    return (
      <div className="flex h-full items-center justify-center p-6 text-sm text-muted-foreground">
        {t("query.runToSeeResults")}
      </div>
    );
  }

  if (result.kind === "mutation") {
    return (
      <div className="flex h-full flex-col justify-center gap-2 p-6 text-sm">
        <p className="font-medium">{t("query.mutationSuccess")}</p>
        {result.rows_affected != null && (
          <p className="text-muted-foreground">
            {t("query.rowsAffected", { count: result.rows_affected })}
          </p>
        )}
        {result.last_insert_rowid != null && (
          <p className="text-muted-foreground">
            {t("query.lastInsertRowid", { id: result.last_insert_rowid })}
          </p>
        )}
        <p className="text-xs text-muted-foreground">
          {t("query.executionMs", { ms: result.execution_ms.toFixed(1) })}
        </p>
      </div>
    );
  }

  const columns = result.columns ?? [];
  const rows = result.rows ?? [];

  if (columns.length === 0) {
    return (
      <div className="flex h-full items-center justify-center p-6 text-sm text-muted-foreground">
        {t("query.noColumns")}
      </div>
    );
  }

  return (
    <div className="flex h-full min-h-0 flex-col">
      <div className="shrink-0 border-b px-4 py-2 text-xs text-muted-foreground">
        {t("query.rowCount", { count: result.row_count ?? 0 })}
        {result.truncated && ` ${t("query.truncated")}`}
        {" · "}
        {t("query.executionMs", { ms: result.execution_ms.toFixed(1) })}
      </div>
      <ScrollArea className="min-h-0 flex-1">
        <div className="min-w-max p-2">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr className="border-b bg-muted/50 text-left text-xs text-muted-foreground">
                {columns.map((col) => (
                  <th key={col} className="whitespace-nowrap px-3 py-2 font-medium">
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.length === 0 ? (
                <tr>
                  <td
                    colSpan={columns.length}
                    className="px-3 py-6 text-center text-muted-foreground"
                  >
                    {t("query.noRows")}
                  </td>
                </tr>
              ) : (
                rows.map((row, rowIndex) => (
                  <tr key={rowIndex} className="border-b border-border/50 hover:bg-muted/30">
                    {columns.map((col) => (
                      <td
                        key={col}
                        className="max-w-[320px] truncate whitespace-nowrap px-3 py-2 font-mono text-xs"
                        title={formatCell(row[col])}
                      >
                        {formatCell(row[col])}
                      </td>
                    ))}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
        <ScrollBar orientation="horizontal" />
      </ScrollArea>
    </div>
  );
}
