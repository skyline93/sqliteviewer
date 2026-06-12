import { renderHook } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { createSchemaEventSource } from "@/api/client";
import { useSchemaEvents } from "@/hooks/useSchemaEvents";
import { useDbStore } from "@/stores/dbStore";
import type { HealthResponse } from "@sqliteviewer/api-types";

type EventHandler = (event: MessageEvent<string>) => void;

class MockEventSource {
  listeners = new Map<string, Set<EventHandler>>();

  addEventListener(type: string, handler: EventHandler): void {
    const handlers = this.listeners.get(type) ?? new Set<EventHandler>();
    handlers.add(handler);
    this.listeners.set(type, handlers);
  }

  removeEventListener(type: string, handler: EventHandler): void {
    this.listeners.get(type)?.delete(handler);
  }

  emit(type: string, data: string): void {
    const event = { data } as MessageEvent<string>;
    this.listeners.get(type)?.forEach((handler) => handler(event));
  }

  close(): void {
    this.listeners.clear();
  }
}

vi.mock("@/api/client", async () => {
  const actual = await vi.importActual<typeof import("@/api/client")>("@/api/client");
  return {
    ...actual,
    createSchemaEventSource: vi.fn(),
  };
});

const mockHealth: HealthResponse = {
  status: "ok",
  readonly: false,
  default_db_id: "shop",
  databases: [{ id: "shop", db_path: "/data/sample_shop.db" }],
};

describe("useSchemaEvents", () => {
  let eventSource: MockEventSource;
  const refreshSchema = vi.fn();

  beforeEach(() => {
    eventSource = new MockEventSource();
    vi.mocked(createSchemaEventSource).mockReturnValue(
      eventSource as unknown as EventSource,
    );

    useDbStore.setState({
      health: mockHealth,
      activeDbId: "shop",
      schemaVersion: "v1",
      refreshSchema,
    } as Partial<ReturnType<typeof useDbStore.getState>>);

    vi.clearAllMocks();
    useDbStore.setState({ refreshSchema });
  });

  it("subscribes to schema events for active database", () => {
    renderHook(() => useSchemaEvents());

    expect(createSchemaEventSource).toHaveBeenCalledWith("shop");
  });

  it("calls refreshSchema when schema_changed is received", () => {
    renderHook(() => useSchemaEvents());

    eventSource.emit("schema_changed", JSON.stringify({ version: "v2" }));

    expect(refreshSchema).toHaveBeenCalledWith("v2");
  });

  it("refreshes when connected version differs from current version", () => {
    renderHook(() => useSchemaEvents());

    eventSource.emit("connected", JSON.stringify({ version: "v2" }));

    expect(refreshSchema).toHaveBeenCalledWith("v2");
  });

  it("does not refresh on connected when version is unchanged", () => {
    renderHook(() => useSchemaEvents());

    eventSource.emit("connected", JSON.stringify({ version: "v1" }));

    expect(refreshSchema).not.toHaveBeenCalled();
  });

  it("closes event source on unmount", () => {
    const closeSpy = vi.spyOn(eventSource, "close");
    const { unmount } = renderHook(() => useSchemaEvents());

    unmount();

    expect(closeSpy).toHaveBeenCalled();
  });
});
