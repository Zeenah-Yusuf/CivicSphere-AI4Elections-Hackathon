import { createFileRoute } from "@tanstack/react-router";
import { useId } from "react";
import { Switch } from "@/components/ui/switch";
import { useAppSettings } from "@/lib/app-settings";

export const Route = createFileRoute("/settings")({
  head: () => ({
    meta: [
      { title: "Settings — CivicSphere NG" },
      { name: "description", content: "Adjust Easy mode, text size, spoken answers, vibration and contrast in CivicSphere NG." },
      { property: "og:title", content: "Settings — CivicSphere NG" },
      { property: "og:description", content: "Adjust Easy mode, text size, spoken answers, vibration and contrast in CivicSphere NG." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: SettingsPage,
});

function Row({ label, hint, checked, onChange }: { label: string; hint: string; checked: boolean; onChange: (v: boolean) => void }) {
  const id = useId();
  return (
    <li className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4 rounded-2xl border-2 border-border bg-card p-4">
      <div className="min-w-0">
        <label htmlFor={id} className="text-lg font-semibold">{label}</label>
        <p id={`${id}-hint`} className="text-muted-foreground">{hint}</p>
      </div>
      <Switch id={id} aria-describedby={`${id}-hint`} checked={checked} onCheckedChange={onChange} className="h-14 w-14" />
    </li>
  );
}

function SettingsPage() {
  const {
    t,
    easyMode,
    setEasyMode,
    highContrast,
    setHighContrast,
    largeText,
    setLargeText,
    readAnswersAloud,
    setReadAnswersAloud,
    haptics,
    setHaptics,
    voiceEnabled,
    setVoiceEnabled,
  } = useAppSettings();
  return (
    <section aria-labelledby="page-title" className="space-y-5">
      <div>
        <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("settings")}</h1>
        <p className="mt-2 text-lg text-muted-foreground">{t("settingsIntro")}</p>
      </div>
      <ul className="space-y-3">
        <Row label={t("easyMode")} hint={t("easyModeHint")} checked={easyMode} onChange={setEasyMode} />
        <Row label={t("voiceSetting")} hint={t("voiceSettingHint")} checked={voiceEnabled} onChange={setVoiceEnabled} />
        <Row label={t("readAnswersAloud")} hint={t("readAnswersAloudHint")} checked={readAnswersAloud} onChange={setReadAnswersAloud} />
        <Row label={t("haptics")} hint={t("hapticsHint")} checked={haptics} onChange={setHaptics} />
        <Row label={t("highContrast")} hint={t("highContrastHint")} checked={highContrast} onChange={setHighContrast} />
        <Row label={t("largeText")} hint={t("largeTextHint")} checked={largeText} onChange={setLargeText} />
      </ul>
    </section>
  );
}
