import type { Node, Edge } from "@xyflow/react";

export const NODE_WIDTH = 280;
const HEADER_HEIGHT = 44;
const ROW_HEIGHT = 32;
const FK_EXTRA_HEIGHT = 16;

interface ColumnLike {
  isForeignKey?: boolean;
  fkTarget?: unknown;
}

export function estimateNodeHeight(columns: ColumnLike[] | number): number {
  if (typeof columns === "number") {
    return HEADER_HEIGHT + columns * ROW_HEIGHT + 12;
  }
  let height = HEADER_HEIGHT + 12;
  for (const col of columns) {
    height += col.isForeignKey && col.fkTarget ? ROW_HEIGHT + FK_EXTRA_HEIGHT : ROW_HEIGHT;
  }
  return height;
}

export async function layoutWithElk(
  nodes: Node[],
  edges: Edge[],
): Promise<Node[]> {
  const ELK = (await import("elkjs/lib/elk.bundled.js")).default;
  const elk = new ELK();

  const graph = {
    id: "root",
    layoutOptions: {
      "elk.algorithm": "layered",
      "elk.direction": "RIGHT",
      "elk.spacing.nodeNode": "80",
      "elk.layered.spacing.nodeNodeBetweenLayers": "120",
      "elk.edgeRouting": "ORTHOGONAL",
      "elk.layered.crossingMinimization.strategy": "LAYER_SWEEP",
      "elk.padding": "[top=40,left=40,bottom=40,right=40]",
    },
    children: nodes.map((node) => {
      const columns =
        (node.data as { columns?: ColumnLike[] }).columns ?? [];
      const height = estimateNodeHeight(columns);
      return {
        id: node.id,
        width: NODE_WIDTH,
        height,
      };
    }),
    edges: edges.map((edge) => ({
      id: edge.id,
      sources: [edge.source],
      targets: [edge.target],
    })),
  };

  const layout = await elk.layout(graph);
  const positioned = new Map(
    (layout.children ?? []).map((child) => [child.id, child]),
  );

  return nodes.map((node) => {
    const elkNode = positioned.get(node.id);
    const columns =
      (node.data as { columns?: ColumnLike[] }).columns ?? [];
    const height = estimateNodeHeight(columns);
    return {
      ...node,
      width: NODE_WIDTH,
      height,
      measured: { width: NODE_WIDTH, height },
      position: {
        x: elkNode?.x ?? 0,
        y: elkNode?.y ?? 0,
      },
    };
  });
}

export { HEADER_HEIGHT, ROW_HEIGHT };
