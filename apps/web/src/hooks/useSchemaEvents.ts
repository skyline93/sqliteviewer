import { useEffect } from "react";
import { createSchemaEventSource } from "@/api/client";
import { useDbStore } from "@/stores/dbStore";

export function useSchemaEvents(): void {
  const health = useDbStore((s) => s.health);
  const activeDbId = useDbStore((s) => s.activeDbId);
  const refreshSchema = useDbStore((s) => s.refreshSchema);

  useEffect(() => {
    if (!health || !activeDbId) {
      return;
    }

    const eventSource = createSchemaEventSource(activeDbId);

    const handleConnected = (event: MessageEvent<string>) => {
      try {
        const payload = JSON.parse(event.data) as { version?: string };
        const currentVersion = useDbStore.getState().schemaVersion;
        if (payload.version && payload.version !== currentVersion) {
          void refreshSchema(payload.version);
        }
      } catch {
        // ignore malformed connected payload
      }
    };

    const handleSchemaChanged = (event: MessageEvent<string>) => {
      try {
        const payload = JSON.parse(event.data) as { version?: string };
        void refreshSchema(payload.version);
      } catch {
        void refreshSchema();
      }
    };

    const handleVisibilityChange = () => {
      if (document.visibilityState === "visible") {
        void refreshSchema();
      }
    };

    eventSource.addEventListener("connected", handleConnected);
    eventSource.addEventListener("schema_changed", handleSchemaChanged);
    document.addEventListener("visibilitychange", handleVisibilityChange);

    return () => {
      eventSource.removeEventListener("connected", handleConnected);
      eventSource.removeEventListener("schema_changed", handleSchemaChanged);
      document.removeEventListener("visibilitychange", handleVisibilityChange);
      eventSource.close();
    };
  }, [health, activeDbId, refreshSchema]);
}
