import { Play } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import { QueryResultsTable } from "@/features/inspector/QueryResultsTable";
import { SqlEditor } from "@/features/inspector/SqlEditor";
import { useDbStore } from "@/stores/dbStore";
import { useInspectorStore } from "@/stores/inspectorStore";

export function InspectorPage() {
  const { t } = useTranslation();
  const readonly = useDbStore((s) => s.health?.readonly ?? false);
  const sql = useInspectorStore((s) => s.sql);
  const activeTable = useInspectorStore((s) => s.activeTable);
  const result = useInspectorStore((s) => s.result);
  const loading = useInspectorStore((s) => s.loading);
  const error = useInspectorStore((s) => s.error);
  const defaultLimit = useInspectorStore((s) => s.defaultLimit);
  const setSql = useInspectorStore((s) => s.setSql);
  const runQuery = useInspectorStore((s) => s.runQuery);

  if (!activeTable && !sql.trim()) {
    return (
      <div className="flex h-full items-center justify-center text-muted-foreground">
        {t("inspector.emptyState")}
      </div>
    );
  }

  return (
    <div className="flex h-full min-h-0 flex-col">
      <div className="flex shrink-0 items-center justify-between border-b px-4 py-2">
        <div className="min-w-0">
          <h2 className="text-sm font-semibold">{t("inspector.title")}</h2>
          {activeTable && (
            <p className="truncate font-mono text-xs text-muted-foreground">{activeTable}</p>
          )}
        </div>
        <div className="flex items-center gap-2">
          <span className="hidden text-xs text-muted-foreground sm:inline">
            {t("inspector.runHint", { limit: defaultLimit })}
          </span>
          <Button
            size="sm"
            onClick={() => {
              void runQuery();
            }}
            disabled={loading}
          >
            <Play className="h-4 w-4" />
            {t("inspector.run")}
          </Button>
        </div>
      </div>

      <div className="flex min-h-0 flex-1 flex-col">
        {readonly && (
          <div className="shrink-0 border-b bg-muted/40 px-4 py-2 text-xs text-muted-foreground">
            {t("inspector.readOnlyBanner")}
          </div>
        )}
        <div className="flex min-h-[160px] flex-[2] flex-col border-b p-3">
          <SqlEditor
            value={sql}
            onChange={setSql}
            onRun={() => {
              void runQuery();
            }}
            disabled={loading}
          />
        </div>
        <div className="min-h-0 flex-[3]">
          <QueryResultsTable result={result} loading={loading} error={error} />
        </div>
      </div>
    </div>
  );
}
