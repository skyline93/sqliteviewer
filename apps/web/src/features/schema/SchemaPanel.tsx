import { useTranslation } from "react-i18next";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { KeyRound, Link2 } from "lucide-react";
import type { TableSchema } from "@sqliteviewer/api-types";

interface SchemaPanelProps {
  schemaDetail: TableSchema;
}

export function SchemaPanel({ schemaDetail }: SchemaPanelProps) {
  const { t } = useTranslation();

  return (
    <ScrollArea className="h-full">
      <div className="mx-auto max-w-4xl p-6">
        <div className="mb-6 flex items-center gap-3">
          <h2 className="text-2xl font-semibold">{schemaDetail.name}</h2>
          <Badge variant="secondary">{schemaDetail.type}</Badge>
        </div>

        <div className="overflow-hidden rounded-lg border">
          <table className="w-full text-sm">
            <thead className="bg-muted/50">
              <tr className="text-left text-xs text-muted-foreground">
                <th className="px-4 py-3 font-medium">{t("schema.column")}</th>
                <th className="px-4 py-3 font-medium">{t("schema.type")}</th>
                <th className="px-4 py-3 font-medium">{t("schema.constraints")}</th>
                <th className="px-4 py-3 font-medium">{t("schema.default")}</th>
              </tr>
            </thead>
            <tbody>
              {schemaDetail.columns.map((col) => (
                <tr key={col.name} className="border-t">
                  <td className="px-4 py-3 font-mono">{col.name}</td>
                  <td className="px-4 py-3">
                    <Badge variant="outline">{col.type}</Badge>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-1">
                      {col.primary_key && (
                        <Badge className="gap-1">
                          <KeyRound className="h-3 w-3" /> {t("schema.primaryKey")}
                        </Badge>
                      )}
                      {col.foreign_key && (
                        <Badge variant="secondary" className="gap-1">
                          <Link2 className="h-3 w-3" />
                          {col.foreign_key.referenced_table}.{col.foreign_key.referenced_column}
                        </Badge>
                      )}
                      {col.not_null && <Badge variant="muted">{t("schema.notNull")}</Badge>}
                    </div>
                  </td>
                  <td className="px-4 py-3 font-mono text-muted-foreground">
                    {col.default == null ? t("schema.nullValue") : String(col.default)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {schemaDetail.foreign_keys.length > 0 && (
          <div className="mt-8">
            <h3 className="mb-3 font-semibold">{t("schema.foreignKeys")}</h3>
            <ul className="space-y-2 text-sm">
              {schemaDetail.foreign_keys.map((fk) => (
                <li key={fk.columns.join("-")} className="rounded-md border px-3 py-2">
                  <span className="font-mono">{fk.columns.join(", ")}</span>
                  {" → "}
                  <span className="font-mono">
                    {fk.referenced_table}({fk.referenced_columns.join(", ")})
                  </span>
                  <span className="ml-2 text-xs text-muted-foreground">
                    {t("schema.onDeleteUpdate", {
                      onDelete: fk.on_delete,
                      onUpdate: fk.on_update,
                    })}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </ScrollArea>
  );
}
