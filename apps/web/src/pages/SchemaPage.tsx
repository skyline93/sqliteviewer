import { useTranslation } from "react-i18next";
import { SchemaPanel } from "@/features/schema/SchemaPanel";
import { useDbStore } from "@/stores/dbStore";

export function SchemaPage() {
  const { t } = useTranslation();
  const schemaDetail = useDbStore((s) => s.schemaDetail);
  const selectedTable = useDbStore((s) => s.selectedTable);

  if (!selectedTable) {
    return (
      <div className="flex h-full items-center justify-center text-muted-foreground">
        {t("schema.selectTable")}
      </div>
    );
  }

  if (!schemaDetail) {
    return (
      <div className="flex h-full items-center justify-center text-muted-foreground">
        {t("schema.loadingFor", { table: selectedTable })}
      </div>
    );
  }

  return <SchemaPanel schemaDetail={schemaDetail} />;
}
