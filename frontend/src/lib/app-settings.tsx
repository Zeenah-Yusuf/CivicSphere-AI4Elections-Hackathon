import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { isLang, type Lang } from "./i18n";
import { translateUi, type UiMessageKey } from "./ui-messages";
import { HAPTIC_EVENT, isHapticKind, vibrate } from "./haptics";

const LANG_KEY = "civicsphere.lang";
const A11Y_KEY = "civicsphere.a11y";

interface StoredSettings {
  hc?: boolean;
  lt?: boolean;
  easy?: boolean;
  audio?: boolean;
  haptics?: boolean;
  voice?: boolean;
}

interface SettingsValue {
  lang: Lang;
  hasChosenLang: boolean;
  ready: boolean;
  setLang: (l: Lang) => void;
  highContrast: boolean;
  setHighContrast: (v: boolean) => void;
  largeText: boolean;
  setLargeText: (v: boolean) => void;
  easyMode: boolean;
  setEasyMode: (v: boolean) => void;
  readAnswersAloud: boolean;
  setReadAnswersAloud: (v: boolean) => void;
  haptics: boolean;
  setHaptics: (v: boolean) => void;
  voiceEnabled: boolean;
  setVoiceEnabled: (v: boolean) => void;
  t: (key: UiMessageKey) => string;
  /** Polling unit chosen in "My unit" (memory only). */
  selectedUnitId: string | null;
  setSelectedUnitId: (id: string | null) => void;
}

const Ctx = createContext<SettingsValue | null>(null);

export function AppSettingsProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>("en");
  const [hasChosenLang, setHasChosen] = useState(true);
  const [ready, setReady] = useState(false);
  const [highContrast, setHC] = useState(false);
  const [largeText, setLT] = useState(false);
  const [easyMode, setEasy] = useState(false);
  const [readAnswersAloud, setReadAnswersAloud] = useState(false);
  const [haptics, setHaptics] = useState(true);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [selectedUnitId, setSelectedUnitId] = useState<string | null>(null);
  const effectiveLargeText = largeText || easyMode;

  useEffect(() => {
    try {
      const stored = localStorage.getItem(LANG_KEY);
      if (isLang(stored)) setLangState(stored);
      else setHasChosen(false);
      const a = JSON.parse(localStorage.getItem(A11Y_KEY) ?? "{}") as StoredSettings;
      setHC(Boolean(a.hc));
      setLT(Boolean(a.lt));
      setEasy(Boolean(a.easy));
      setReadAnswersAloud(a.audio === undefined ? Boolean(a.easy) : Boolean(a.audio));
      setHaptics(a.haptics !== false);
      setVoiceEnabled(a.voice !== false);
    } catch {
      setHasChosen(false);
    }
    setReady(true);
  }, []);

  useEffect(() => {
    const root = document.documentElement;
    root.classList.toggle("hc", highContrast);
    root.classList.toggle("lt", effectiveLargeText);
    root.classList.toggle("easy", easyMode);
    root.lang = lang;
    if (ready) {
      try {
        localStorage.setItem(A11Y_KEY, JSON.stringify({
          hc: highContrast,
          lt: largeText,
          easy: easyMode,
          audio: readAnswersAloud,
          haptics,
          voice: voiceEnabled,
        }));
      } catch {
        /* storage unavailable */
      }
    }
  }, [highContrast, largeText, effectiveLargeText, easyMode, readAnswersAloud, haptics, voiceEnabled, lang, ready]);

  useEffect(() => {
    const onFeedback = (event: Event) => {
      const kind = (event as CustomEvent<unknown>).detail;
      if (isHapticKind(kind)) vibrate(kind, haptics);
    };
    window.addEventListener(HAPTIC_EVENT, onFeedback);
    return () => window.removeEventListener(HAPTIC_EVENT, onFeedback);
  }, [haptics]);

  const setLang = useCallback((l: Lang) => {
    setLangState(l);
    setHasChosen(true);
    try {
      localStorage.setItem(LANG_KEY, l);
    } catch {
      /* storage unavailable */
    }
  }, []);

  const setEasyMode = useCallback((value: boolean) => {
    setEasy(value);
    if (value) setReadAnswersAloud(true);
  }, []);

  const value = useMemo<SettingsValue>(
    () => ({
      lang,
      hasChosenLang,
      ready,
      setLang,
      highContrast,
      setHighContrast: setHC,
      largeText: effectiveLargeText,
      setLargeText: setLT,
      easyMode,
      setEasyMode,
      readAnswersAloud,
      setReadAnswersAloud,
      haptics,
      setHaptics,
      voiceEnabled,
      setVoiceEnabled,
      t: (key) => translateUi(lang, key, easyMode),
      selectedUnitId,
      setSelectedUnitId,
    }),
    [lang, hasChosenLang, ready, setLang, highContrast, effectiveLargeText, easyMode, setEasyMode, readAnswersAloud, haptics, voiceEnabled, selectedUnitId],
  );

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

/** For screens that may render outside the provider (root 404/error pages). */
export function useOptionalT(): (key: UiMessageKey) => string {
  const v = useContext(Ctx);
  return v ? v.t : (key) => translateUi("en", key);
}

export function useAppSettings() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useAppSettings must be used inside AppSettingsProvider");
  return v;
}
