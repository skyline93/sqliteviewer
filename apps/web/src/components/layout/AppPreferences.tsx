import { Languages, Moon, Sun } from "lucide-react";
import { useTranslation } from "react-i18next";
import { changeLanguage } from "@/app/providers/I18nProvider";
import { useTheme } from "@/app/providers/ThemeProvider";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
} from "@/components/ui/select";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import { supportedLocales, type SupportedLocale } from "@/i18n";

export function AppPreferences() {
  const { t, i18n } = useTranslation();
  const { theme, toggleTheme } = useTheme();

  const handleLanguageChange = (locale: string) => {
    if ((supportedLocales as readonly string[]).includes(locale)) {
      void changeLanguage(locale as SupportedLocale);
    }
  };

  const currentLocale = supportedLocales.includes(i18n.language as SupportedLocale)
    ? (i18n.language as SupportedLocale)
    : "en";

  return (
    <div className="flex shrink-0 items-center gap-1">
      <Tooltip>
        <TooltipTrigger asChild>
          <Button
            variant="ghost"
            size="icon"
            className="h-8 w-8 shrink-0"
            onClick={toggleTheme}
            aria-label={t("header.toggleTheme")}
          >
            {theme === "dark" ? (
              <Sun className="h-4 w-4 text-muted-foreground" />
            ) : (
              <Moon className="h-4 w-4 text-muted-foreground" />
            )}
          </Button>
        </TooltipTrigger>
        <TooltipContent side="bottom">{t("header.toggleTheme")}</TooltipContent>
      </Tooltip>

      <Select value={currentLocale} onValueChange={handleLanguageChange}>
        <Tooltip>
          <TooltipTrigger asChild>
            <SelectTrigger
              className="h-8 w-8 min-w-8 max-w-8 shrink-0 justify-center gap-0 border-none bg-transparent p-0 shadow-none focus:ring-0 [&>svg:last-child]:hidden"
              aria-label={t("header.language")}
            >
              <Languages className="h-4 w-4 shrink-0 text-muted-foreground" />
            </SelectTrigger>
          </TooltipTrigger>
          <TooltipContent side="bottom">{t(`language.${currentLocale}`)}</TooltipContent>
        </Tooltip>
        <SelectContent align="end" side="bottom">
          {supportedLocales.map((locale) => (
            <SelectItem key={locale} value={locale}>
              {t(`language.${locale}`)}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
