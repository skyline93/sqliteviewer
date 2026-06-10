import { Database } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import type { AppTab } from "@/components/layout/AppShell";
import { AppPreferences } from "@/components/layout/AppPreferences";
import { DatabaseSwitcher } from "@/components/layout/DatabaseSwitcher";

interface HeaderProps {
  activeTab: AppTab;
  onTabChange: (tab: string) => void;
  onDbSwitch?: () => void;
}

export function Header({ activeTab, onTabChange, onDbSwitch }: HeaderProps) {
  const { t } = useTranslation();

  return (
    <header className="flex h-14 shrink-0 items-center justify-between border-b bg-card px-4">
      <div className="flex min-w-0 items-center gap-3">
        <div className="flex shrink-0 items-center gap-2">
          <Database className="h-5 w-5 text-primary" />
          <span className="text-lg font-semibold tracking-tight">{t("app.name")}</span>
        </div>
        <div className="h-5 w-px shrink-0 bg-border/60" aria-hidden />
        <DatabaseSwitcher onSwitch={onDbSwitch} />
      </div>
      <div className="flex items-center gap-2">
        <Tabs value={activeTab} onValueChange={onTabChange}>
          <TabsList>
            <TabsTrigger value="er">{t("nav.diagram")}</TabsTrigger>
            <TabsTrigger value="schema">{t("nav.schema")}</TabsTrigger>
            <TabsTrigger value="inspector">{t("nav.query")}</TabsTrigger>
          </TabsList>
        </Tabs>
        <AppPreferences />
      </div>
    </header>
  );
}
