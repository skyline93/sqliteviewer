import type { ReactNode } from "react";
import { AlertCircle, RefreshCw } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import { useDbStore } from "@/stores/dbStore";

export function ErrorState() {
  const { t } = useTranslation();
  const error = useDbStore((s) => s.error);
  const refresh = useDbStore((s) => s.refresh);

  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4 p-8 text-center">
      <AlertCircle className="h-12 w-12 text-destructive" />
      <div>
        <h1 className="text-xl font-semibold">{t("connection.title")}</h1>
        <p className="mt-2 max-w-md text-muted-foreground">{error ?? t("errors.connectionFailed")}</p>
      </div>
      <p className="max-w-lg text-sm text-muted-foreground">{t("connection.hint")}</p>
      <Button onClick={() => void refresh()}>
        <RefreshCw className="h-4 w-4" />
        {t("connection.retry")}
      </Button>
    </div>
  );
}

export function LoadingState({ children }: { children?: ReactNode }) {
  const { t } = useTranslation();

  return (
    <div className="flex min-h-screen items-center justify-center">
      {children ?? <p className="text-muted-foreground">{t("connection.loadingSchema")}</p>}
    </div>
  );
}
