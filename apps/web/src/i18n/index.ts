import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import en from "@/i18n/locales/en.json";
import ja from "@/i18n/locales/ja.json";
import zhCN from "@/i18n/locales/zh-CN.json";
import zhTW from "@/i18n/locales/zh-TW.json";

export const LOCALE_STORAGE_KEY = "sqliteviewer:locale";

export const supportedLocales = ["en", "zh-CN", "zh-TW", "ja"] as const;
export type SupportedLocale = (typeof supportedLocales)[number];

function isSupportedLocale(value: string | null): value is SupportedLocale {
  return value !== null && (supportedLocales as readonly string[]).includes(value);
}

export function getStoredLocale(): SupportedLocale {
  const stored = localStorage.getItem(LOCALE_STORAGE_KEY);
  if (isSupportedLocale(stored)) {
    return stored;
  }
  return "en";
}

export function setStoredLocale(locale: SupportedLocale): void {
  localStorage.setItem(LOCALE_STORAGE_KEY, locale);
}

void i18n.use(initReactI18next).init({
  resources: {
    en: { translation: en },
    "zh-CN": { translation: zhCN },
    "zh-TW": { translation: zhTW },
    ja: { translation: ja },
  },
  lng: getStoredLocale(),
  fallbackLng: "en",
  interpolation: {
    escapeValue: false,
  },
});

export default i18n;
