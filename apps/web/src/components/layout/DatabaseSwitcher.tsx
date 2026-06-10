import { Loader2 } from "lucide-react";
import { useTranslation } from "react-i18next";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
} from "@/components/ui/select";
import { basename, cn } from "@/lib/utils";
import { useDbStore } from "@/stores/dbStore";

const pillClassName =
  "flex h-8 max-w-[min(240px,42vw)] items-center gap-1.5 rounded-full border border-border/50 bg-muted/40 px-2.5 text-sm";

function PillContent({ dbPath, loading }: { dbPath: string; loading?: boolean }) {
  return (
    <>
      {loading && (
        <Loader2 className="h-3.5 w-3.5 shrink-0 animate-spin text-muted-foreground" />
      )}
      <span className="truncate font-medium">{basename(dbPath)}</span>
    </>
  );
}

interface DatabaseSwitcherProps {
  onSwitch?: () => void;
}

export function DatabaseSwitcher({ onSwitch }: DatabaseSwitcherProps) {
  const { t } = useTranslation();
  const health = useDbStore((s) => s.health);
  const activeDbId = useDbStore((s) => s.activeDbId);
  const loading = useDbStore((s) => s.loading);
  const switchDatabase = useDbStore((s) => s.switchDatabase);

  const databases = health?.databases ?? [];
  const activeDb = databases.find((db) => db.id === activeDbId);

  const handleDbChange = (dbId: string) => {
    if (dbId === activeDbId) {
      return;
    }
    void switchDatabase(dbId).then(() => {
      onSwitch?.();
    });
  };

  if (databases.length === 0) {
    return (
      <span className="max-w-[min(240px,42vw)] truncate text-sm text-muted-foreground">
        —
      </span>
    );
  }

  return (
    <Select value={activeDbId ?? undefined} onValueChange={handleDbChange}>
      <SelectTrigger
        className={cn(
          pillClassName,
          "hover:bg-muted/60 shadow-none focus:ring-2 focus:ring-ring disabled:opacity-70",
        )}
        disabled={loading}
        aria-label={t("header.selectDatabase")}
      >
        <PillContent dbPath={activeDb?.db_path ?? databases[0].db_path} loading={loading} />
      </SelectTrigger>
      <SelectContent>
        {databases.map((db) => (
          <SelectItem key={db.id} value={db.id}>
            {basename(db.db_path)}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}
