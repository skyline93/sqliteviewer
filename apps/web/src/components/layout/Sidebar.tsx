import { useMemo, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { Eye, Pin, PinOff, Table2 } from "lucide-react";
import type { AppTab } from "@/components/layout/AppShell";
import { SidebarToggle } from "@/components/layout/SidebarToggle";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import { useDbStore } from "@/stores/dbStore";
import { useInspectorStore } from "@/stores/inspectorStore";

interface SidebarProps {
  activeTab: AppTab;
  pinned: boolean;
  onTogglePin: () => void;
  onClose: () => void;
}

export function Sidebar({ activeTab, pinned, onTogglePin, onClose }: SidebarProps) {
  const { t } = useTranslation();
  const tables = useDbStore((s) => s.tables);
  const selectedTable = useDbStore((s) => s.selectedTable);
  const selectTable = useDbStore((s) => s.selectTable);
  const activeInspectorTable = useInspectorStore((s) => s.activeTable);
  const navigate = useNavigate();
  const location = useLocation();
  const [query, setQuery] = useState("");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return tables;
    return tables.filter((table) => table.name.toLowerCase().includes(q));
  }, [tables, query]);

  const highlightedTable =
    activeTab === "inspector" ? activeInspectorTable : selectedTable;

  return (
    <aside className="relative flex h-full w-full flex-col overflow-hidden rounded-r-xl border-y border-r bg-card shadow-md">
      <div className="flex items-center gap-2 p-3">
        <Input
          placeholder={t("sidebar.searchPlaceholder")}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="h-8 flex-1"
        />
        <Tooltip>
          <TooltipTrigger asChild>
            <Button
              variant="ghost"
              size="icon"
              className={cn(
                "h-8 w-8 shrink-0",
                pinned ? "text-primary" : "text-muted-foreground",
              )}
              onClick={onTogglePin}
              aria-label={pinned ? t("sidebar.unpin") : t("sidebar.pin")}
            >
              {pinned ? <PinOff className="h-4 w-4" /> : <Pin className="h-4 w-4" />}
            </Button>
          </TooltipTrigger>
          <TooltipContent side="bottom">
            {pinned ? t("sidebar.unpin") : t("sidebar.pin")}
          </TooltipContent>
        </Tooltip>
      </div>
      <SidebarToggle
        direction="collapse"
        onClick={onClose}
        className="absolute -right-3 top-1/2 z-10 -translate-y-1/2"
      />
      <ScrollArea className="flex-1">
        <div className="space-y-0.5 p-2">
          {filtered.map((table) => {
            const isSelected = highlightedTable === table.name;
            return (
              <button
                key={table.name}
                type="button"
                onClick={() => {
                  if (activeTab === "inspector") {
                    navigate(`/inspector/${table.name}`);
                    return;
                  }
                  void selectTable(table.name);
                  if (location.pathname.startsWith("/schema")) {
                    navigate(`/schema/${table.name}`);
                  }
                }}
                className={cn(
                  "flex w-full items-center gap-2 rounded-lg px-2 py-2 text-left text-sm transition-colors hover:bg-accent",
                  isSelected && "bg-accent text-accent-foreground shadow-sm",
                )}
              >
                {table.type === "view" ? (
                  <Eye className="h-4 w-4 shrink-0 text-muted-foreground" />
                ) : (
                  <Table2 className="h-4 w-4 shrink-0 text-muted-foreground" />
                )}
                <span className="truncate font-mono">{table.name}</span>
                {table.type === "view" && (
                  <Badge variant="muted" className="ml-auto shrink-0">
                    {t("sidebar.view")}
                  </Badge>
                )}
              </button>
            );
          })}
          {filtered.length === 0 && (
            <p className="px-2 py-4 text-center text-xs text-muted-foreground">
              {t("sidebar.noTablesMatch")}
            </p>
          )}
        </div>
      </ScrollArea>
    </aside>
  );
}
