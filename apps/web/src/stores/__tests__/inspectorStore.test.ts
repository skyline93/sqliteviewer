import { describe, expect, it } from "vitest";
import { defaultTableSql } from "@/stores/inspectorStore";

describe("defaultTableSql", () => {
  it("quotes table name and adds limit", () => {
    expect(defaultTableSql("goals")).toBe('select * from "goals" limit 100;');
  });

  it("quotes underscore table names", () => {
    expect(defaultTableSql("order_items")).toBe(
      'select * from "order_items" limit 100;',
    );
  });

  it("rejects invalid identifiers", () => {
    expect(() => defaultTableSql("bad-name")).toThrow("invalid_table_name:bad-name");
  });
});
