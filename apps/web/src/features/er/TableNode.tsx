import { memo } from "react";
import { Handle, Position, type NodeProps } from "@xyflow/react";
import { KeyRound, Link2, Table2 } from "lucide-react";
import { cn } from "@/lib/utils";
import type { ERNodeColumn } from "@sqliteviewer/api-types";
import { useDbStore } from "@/stores/dbStore";
import { NODE_WIDTH } from "@/features/er/useElkLayout";

export interface TableNodeData {
  tableName: string;
  columns: ERNodeColumn[];
  handleColumns: { source: string[]; target: string[] };
  [key: string]: unknown;
}

function TableNodeComponent({ id, data }: NodeProps) {
  const nodeData = data as TableNodeData;
  const selectedTable = useDbStore((s) => s.selectedTable);
  const isSelected = selectedTable === id;
  const sourceHandles = new Set(nodeData.handleColumns?.source ?? []);
  const targetHandles = new Set(nodeData.handleColumns?.target ?? []);

  return (
    <div
      style={{ width: NODE_WIDTH }}
      className={cn(
        "rounded-lg border bg-card text-card-foreground shadow-sm transition-shadow",
        isSelected && "ring-2 ring-primary shadow-md",
      )}
    >
      <div className="flex items-center gap-2 border-b bg-muted/60 px-3 py-2.5">
        <Table2 className="h-4 w-4 shrink-0 text-primary" />
        <span className="truncate font-semibold text-sm">{nodeData.tableName}</span>
      </div>
      <div className="divide-y divide-border">
        {nodeData.columns.map((col) => (
          <div
            key={col.name}
            className={cn(
              "relative px-3 py-1.5 text-xs",
              col.isPrimaryKey && "bg-primary/5 font-medium",
              col.isForeignKey && "border-l-2 border-dashed border-primary/40",
            )}
          >
            {targetHandles.has(col.name) && (
              <Handle
                type="target"
                position={Position.Left}
                id={col.name}
                className="!-left-1 !h-2 !w-2 !border-primary !bg-background"
              />
            )}
            <div className="flex items-center gap-1.5">
              {col.isPrimaryKey ? (
                <KeyRound className="h-3 w-3 shrink-0 text-amber-600 dark:text-amber-400" />
              ) : col.isForeignKey ? (
                <Link2 className="h-3 w-3 shrink-0 text-primary" />
              ) : (
                <span className="inline-block h-3 w-3 shrink-0" />
              )}
              <span className="min-w-0 flex-1 break-all font-mono leading-tight">
                {col.name}
              </span>
              <span className="shrink-0 text-muted-foreground">{col.type}</span>
            </div>
            {col.isForeignKey && col.fkTarget && (
              <div className="mt-0.5 pl-[18px] text-[10px] text-primary/80">
                → {col.fkTarget.table}.{col.fkTarget.column}
              </div>
            )}
            {sourceHandles.has(col.name) && (
              <Handle
                type="source"
                position={Position.Right}
                id={col.name}
                className="!-right-1 !h-2 !w-2 !border-primary !bg-background"
              />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export const TableNode = memo(TableNodeComponent);
