import { ChevronLeft, ChevronRight } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import { cn } from "@/lib/utils";

interface SidebarToggleProps {
  direction: "collapse" | "expand";
  onClick: () => void;
  className?: string;
}

export function SidebarToggle({ direction, onClick, className }: SidebarToggleProps) {
  const { t } = useTranslation();
  const label = direction === "collapse" ? t("sidebar.collapse") : t("sidebar.expand");
  const Icon = direction === "collapse" ? ChevronLeft : ChevronRight;

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <Button
          variant="ghost"
          size="icon"
          className={cn(
            "h-7 w-7 rounded-full border border-border/50 bg-card/75 text-muted-foreground shadow-sm backdrop-blur-sm",
            "hover:border-border hover:bg-card hover:text-foreground",
            className,
          )}
          onClick={onClick}
          aria-label={label}
        >
          <Icon className="h-3.5 w-3.5" />
        </Button>
      </TooltipTrigger>
      <TooltipContent side="right">{label}</TooltipContent>
    </Tooltip>
  );
}
