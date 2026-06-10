import { describe, expect, it } from "vitest";
import { buildColumnHandleSets } from "@/features/er/columnHandles";

describe("buildColumnHandleSets", () => {
  it("maps single-column FK edges to source and target handles", () => {
    const edges = [
      {
        source: "orders",
        target: "customers",
        sourceHandle: "customer_id",
        targetHandle: "id",
      },
    ];

    const orderHandles = buildColumnHandleSets("orders", edges);
    expect([...orderHandles.source]).toEqual(["customer_id"]);
    expect([...orderHandles.target]).toEqual([]);

    const customerHandles = buildColumnHandleSets("customers", edges);
    expect([...customerHandles.source]).toEqual([]);
    expect([...customerHandles.target]).toEqual(["id"]);
  });

  it("returns empty sets for tables without FK relationships", () => {
    const edges = [
      {
        source: "orders",
        target: "customers",
        sourceHandle: "customer_id",
        targetHandle: "id",
      },
    ];

    const handles = buildColumnHandleSets("products", edges);
    expect([...handles.source]).toEqual([]);
    expect([...handles.target]).toEqual([]);
  });

  it("ignores composite FK edges with null handles", () => {
    const edges = [
      {
        source: "line_items",
        target: "orders",
        sourceHandle: null,
        targetHandle: null,
      },
    ];

    const lineItemHandles = buildColumnHandleSets("line_items", edges);
    expect([...lineItemHandles.source]).toEqual([]);
    expect([...lineItemHandles.target]).toEqual([]);

    const orderHandles = buildColumnHandleSets("orders", edges);
    expect([...orderHandles.source]).toEqual([]);
    expect([...orderHandles.target]).toEqual([]);
  });
});
