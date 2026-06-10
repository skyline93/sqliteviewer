import { describe, expect, it } from "vitest";
import type { Edge, Node } from "@xyflow/react";
import { estimateNodeHeight, layoutWithElk } from "@/features/er/useElkLayout";

describe("useElkLayout", () => {
  it("estimateNodeHeight scales with column count", () => {
    expect(estimateNodeHeight(0)).toBeGreaterThan(40);
    expect(estimateNodeHeight(5)).toBeGreaterThan(estimateNodeHeight(2));
    expect(
      estimateNodeHeight([
        { isForeignKey: true, fkTarget: { table: "goals", column: "id" } },
      ]),
    ).toBeGreaterThan(estimateNodeHeight([{}]));
  });

  it("layoutWithElk assigns positions to nodes", async () => {
    const nodes: Node[] = [
      {
        id: "parent",
        type: "tableNode",
        data: { tableName: "parent", columns: [{ name: "id", type: "TEXT" }] },
        position: { x: 0, y: 0 },
      },
      {
        id: "child",
        type: "tableNode",
        data: {
          tableName: "child",
          columns: [
            { name: "id", type: "INTEGER" },
            { name: "parent_id", type: "TEXT" },
          ],
        },
        position: { x: 0, y: 0 },
      },
    ];
    const edges: Edge[] = [
      {
        id: "e1",
        source: "child",
        target: "parent",
        data: {},
      },
    ];

    const result = await layoutWithElk(nodes, edges);
    expect(result).toHaveLength(2);
    for (const node of result) {
      expect(typeof node.position.x).toBe("number");
      expect(typeof node.position.y).toBe("number");
    }
    const child = result.find((n) => n.id === "child")!;
    const parent = result.find((n) => n.id === "parent")!;
    expect(child.position.x).not.toBe(parent.position.x);
  });
});
