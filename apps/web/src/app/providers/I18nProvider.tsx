import { useEffect, type ReactNode } from "react";
import { I18nextProvider } from "react-i18next";
import i18n, {
  setStoredLocale,
  supportedLocales,
  type SupportedLocale,
} from "@/i18n";

function syncDocumentLang(locale: string): void {
  document.documentElement.lang = locale;
}

export function I18nProvider({ children }: { children: ReactNode }) {
  useEffect(() => {
    syncDocumentLang(i18n.language);

    const handleLanguageChanged = (locale: string) => {
      syncDocumentLang(locale);
      if ((supportedLocales as readonly string[]).includes(locale)) {
        setStoredLocale(locale as SupportedLocale);
      }
    };

    i18n.on("languageChanged", handleLanguageChanged);
    return () => {
      i18n.off("languageChanged", handleLanguageChanged);
    };
  }, []);

  return <I18nextProvider i18n={i18n}>{children}</I18nextProvider>;
}

export function changeLanguage(locale: SupportedLocale): Promise<void> {
  setStoredLocale(locale);
  return i18n.changeLanguage(locale).then(() => undefined);
}
