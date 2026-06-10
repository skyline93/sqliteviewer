import {
  BaseEdge,
  EdgeLabelRenderer,
  getBezierPath,
  type EdgeProps,
} from "@xyflow/react";
import { cn } from "@/lib/utils";
import type { EREdgeData } from "@sqliteviewer/api-types";
import { useDbStore } from "@/stores/dbStore";

export function RelationshipEdge({
  id,
  source,
  target,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  data,
  markerEnd,
}: EdgeProps) {
  const edgeData = data as EREdgeData | undefined;
  const selectedTable = useDbStore((s) => s.selectedTable);
  const isHighlighted =
    selectedTable !== null && (source === selectedTable || target === selectedTable);
  const isSelfLoop = source === target;

  let edgePath: string;
  let labelX: number;
  let labelY: number;

  if (isSelfLoop) {
    const loopRadius = 40;
    edgePath = `M ${sourceX} ${sourceY} C ${sourceX + loopRadius} ${sourceY - loopRadius * 2}, ${targetX - loopRadius} ${targetY - loopRadius * 2}, ${targetX} ${targetY}`;
    labelX = sourceX;
    labelY = sourceY - loopRadius * 2;
  } else {
    [edgePath, labelX, labelY] = getBezierPath({
      sourceX,
      sourceY,
      sourcePosition,
      targetX,
      targetY,
      targetPosition,
    });
  }

  return (
    <>
      <BaseEdge
        id={id}
        path={edgePath}
        markerEnd={markerEnd}
        className={cn(isHighlighted && "edge-highlight")}
      />
      {edgeData && (
        <EdgeLabelRenderer>
          <div
            style={{
              transform: `translate(-50%, -50%) translate(${labelX}px, ${labelY}px)`,
            }}
            className={cn(
              "pointer-events-none absolute rounded bg-background/90 px-1.5 py-0.5 text-[10px] text-muted-foreground shadow-sm",
              isHighlighted && "text-primary",
            )}
          >
            {edgeData.fromColumns.join(",")} → {edgeData.toColumns.join(",")}
          </div>
        </EdgeLabelRenderer>
      )}
    </>
  );
}
