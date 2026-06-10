import type { EREdge } from "@sqliteviewer/api-types";

export interface ColumnHandleSets {
  source: Set<string>;
  target: Set<string>;
}

export function buildColumnHandleSets(
  tableId: string,
  edges: Pick<EREdge, "source" | "target" | "sourceHandle" | "targetHandle">[],
): ColumnHandleSets {
  const source = new Set<string>();
  const target = new Set<string>();

  for (const edge of edges) {
    if (edge.source === tableId && edge.sourceHandle) {
      source.add(edge.sourceHandle);
    }
    if (edge.target === tableId && edge.targetHandle) {
      target.add(edge.targetHandle);
    }
  }

  return { source, target };
}

export function toHandleColumns(sets: ColumnHandleSets): {
  source: string[];
  target: string[];
} {
  return {
    source: [...sets.source],
    target: [...sets.target],
  };
}
