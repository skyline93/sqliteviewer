import { useCallback, useEffect, useRef, useState, type CSSProperties } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
import { ErrorState, LoadingState } from "@/components/layout/ErrorState";
import { Header } from "@/components/layout/Header";
import { Sidebar } from "@/components/layout/Sidebar";
import { SidebarToggle } from "@/components/layout/SidebarToggle";
import { TooltipProvider } from "@/components/ui/tooltip";
import { useSchemaEvents } from "@/hooks/useSchemaEvents";
import { cn } from "@/lib/utils";
import { ErDiagramPage } from "@/pages/ErDiagramPage";
import { InspectorPage } from "@/pages/InspectorPage";
import { SchemaPage } from "@/pages/SchemaPage";
import { useDbStore } from "@/stores/dbStore";
import { useInspectorStore } from "@/stores/inspectorStore";

export type AppTab = "er" | "schema" | "inspector";

const SIDEBAR_OPEN_STORAGE_KEY = "sqliteviewer:sidebarOpen";
const SIDEBAR_PINNED_STORAGE_KEY = "sqliteviewer:sidebarPinned";
const SIDEBAR_WIDTH = "w-60";
const SIDEBAR_OFFSET_OPEN = "15rem";
const SIDEBAR_AUTO_CLOSE_DELAY_MS = 150;

function readSidebarPinned(): boolean {
  return localStorage.getItem(SIDEBAR_PINNED_STORAGE_KEY) === "true";
}

function readSidebarOpen(pinned: boolean): boolean {
  if (!pinned) return false;
  return localStorage.getItem(SIDEBAR_OPEN_STORAGE_KEY) !== "false";
}

function tabFromPath(pathname: string): AppTab {
  if (pathname.startsWith("/schema")) return "schema";
  if (pathname.startsWith("/inspector")) return "inspector";
  return "er";
}

export function AppShell() {
  const { table } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const initialize = useDbStore((s) => s.initialize);
  const loading = useDbStore((s) => s.loading);
  const error = useDbStore((s) => s.error);
  const health = useDbStore((s) => s.health);
  const selectTable = useDbStore((s) => s.selectTable);
  const selectedTable = useDbStore((s) => s.selectedTable);
  const tables = useDbStore((s) => s.tables);
  const openTable = useInspectorStore((s) => s.openTable);
  const activeInspectorTable = useInspectorStore((s) => s.activeTable);
  const [activeTab, setActiveTab] = useState<AppTab>(() => tabFromPath(location.pathname));
  const [sidebarPinned, setSidebarPinned] = useState(readSidebarPinned);
  const [sidebarOpen, setSidebarOpen] = useState(() =>
    readSidebarOpen(readSidebarPinned()),
  );
  const sidebarCloseTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    void initialize();
  }, [initialize]);

  useEffect(() => {
    localStorage.setItem(SIDEBAR_PINNED_STORAGE_KEY, String(sidebarPinned));
  }, [sidebarPinned]);

  useEffect(() => {
    if (sidebarPinned) {
      localStorage.setItem(SIDEBAR_OPEN_STORAGE_KEY, String(sidebarOpen));
    }
  }, [sidebarOpen, sidebarPinned]);

  useEffect(() => {
    return () => {
      if (sidebarCloseTimerRef.current) {
        clearTimeout(sidebarCloseTimerRef.current);
      }
    };
  }, []);

  useSchemaEvents();

  useEffect(() => {
    setActiveTab(tabFromPath(location.pathname));
  }, [location.pathname]);

  useEffect(() => {
    if (location.pathname.startsWith("/schema") && table) {
      void selectTable(table);
    }
  }, [location.pathname, table, selectTable]);

  useEffect(() => {
    if (location.pathname.startsWith("/inspector") && table) {
      void openTable(table);
    }
  }, [location.pathname, table, openTable]);

  useEffect(() => {
    if (!table || tables.length === 0) {
      return;
    }
    const tableMissing = !tables.some((entry) => entry.name === table);
    if (tableMissing && location.pathname.startsWith("/schema")) {
      navigate("/schema");
    }
    if (tableMissing && location.pathname.startsWith("/inspector")) {
      navigate("/inspector");
    }
  }, [table, tables, location.pathname, navigate]);

  const clearSidebarCloseTimer = useCallback(() => {
    if (sidebarCloseTimerRef.current) {
      clearTimeout(sidebarCloseTimerRef.current);
      sidebarCloseTimerRef.current = null;
    }
  }, []);

  const handleSidebarMouseEnter = useCallback(() => {
    clearSidebarCloseTimer();
  }, [clearSidebarCloseTimer]);

  const handleSidebarMouseLeave = useCallback(() => {
    if (sidebarPinned) return;
    clearSidebarCloseTimer();
    sidebarCloseTimerRef.current = setTimeout(() => {
      setSidebarOpen(false);
    }, SIDEBAR_AUTO_CLOSE_DELAY_MS);
  }, [sidebarPinned, clearSidebarCloseTimer]);

  const handleMainClick = useCallback(() => {
    if (!sidebarPinned && sidebarOpen) {
      setSidebarOpen(false);
    }
  }, [sidebarPinned, sidebarOpen]);

  const toggleSidebarPinned = useCallback(() => {
    setSidebarPinned((prev) => {
      const next = !prev;
      if (!next) {
        setSidebarOpen(false);
      }
      return next;
    });
  }, []);

  const handleTabChange = (tab: string) => {
    const next = tab as AppTab;
    setActiveTab(next);
    if (next === "er") {
      navigate("/");
    } else if (next === "schema") {
      const name = selectedTable ?? table;
      navigate(name ? `/schema/${name}` : "/schema");
    } else {
      const name = activeInspectorTable ?? table;
      navigate(name ? `/inspector/${name}` : "/inspector");
    }
  };

  if (loading && !health) {
    return <LoadingState />;
  }

  if (error && !health) {
    return <ErrorState />;
  }

  return (
    <TooltipProvider>
      <div className="flex h-screen flex-col overflow-hidden">
        <Header
          activeTab={activeTab}
          onTabChange={handleTabChange}
          onDbSwitch={() => navigate("/")}
        />
        <div
          className="relative min-h-0 flex-1 overflow-hidden"
          style={
            {
              "--sidebar-offset":
                sidebarOpen && activeTab === "er" ? SIDEBAR_OFFSET_OPEN : "0px",
            } as CSSProperties
          }
        >
          <main
            className={cn(
              "flex h-full min-w-0 flex-col transition-[margin-left] duration-300 ease-in-out",
              activeTab === "inspector" && sidebarOpen && "ml-60",
            )}
            onClick={handleMainClick}
          >
            <div className="min-h-0 flex-1">
              {activeTab === "er" && <ErDiagramPage />}
              {activeTab === "schema" && <SchemaPage />}
              {activeTab === "inspector" && <InspectorPage />}
            </div>
          </main>
          {!sidebarPinned && !sidebarOpen && (
            <div
              className="absolute left-0 top-0 bottom-0 z-30 w-3"
              onMouseEnter={() => setSidebarOpen(true)}
            />
          )}
          <div
            className={cn(
              "absolute inset-y-0 left-0 z-20 transition-transform duration-300 ease-in-out",
              SIDEBAR_WIDTH,
              sidebarOpen ? "translate-x-0" : "-translate-x-full pointer-events-none",
            )}
            onMouseEnter={handleSidebarMouseEnter}
            onMouseLeave={handleSidebarMouseLeave}
          >
            <Sidebar
              activeTab={activeTab}
              pinned={sidebarPinned}
              onTogglePin={toggleSidebarPinned}
              onClose={() => setSidebarOpen(false)}
            />
          </div>
          {!sidebarOpen && (
            <SidebarToggle
              direction="expand"
              onClick={() => setSidebarOpen(true)}
              className="absolute left-0 top-1/2 z-30 -translate-y-1/2"
            />
          )}
        </div>
      </div>
    </TooltipProvider>
  );
}
