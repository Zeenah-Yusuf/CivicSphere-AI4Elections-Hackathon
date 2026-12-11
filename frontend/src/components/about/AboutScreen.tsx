import { ExternalLink } from "lucide-react";
import { useAppSettings } from "@/lib/app-settings";
import type { UiMessageKey } from "@/lib/ui-messages";

const SECTIONS = [
  { id: "what", title: "aboutWhatTitle", text: "aboutWhatText" },
  { id: "answers", title: "aboutAnswersTitle", text: "aboutAnswersText" },
  { id: "people", title: "aboutPeopleTitle", text: "aboutPeopleText" },
  { id: "privacy", title: "aboutPrivacyTitle", text: "aboutPrivacyText" },
  { id: "voice", title: "aboutVoiceTitle", text: "aboutVoiceText" },
  { id: "languages", title: "aboutLanguagesTitle", text: "aboutLanguagesText" },
  { id: "nonpartisan", title: "aboutNonpartisanTitle", text: "aboutNonpartisanText" },
  { id: "limits", title: "aboutLimitsTitle", text: "aboutLimitsText" },
  { id: "built", title: "aboutBuiltTitle", text: "aboutBuiltText" },
] as const satisfies readonly { id: string; title: UiMessageKey; text: UiMessageKey }[];

export function AboutScreen() {
  const { t } = useAppSettings();
  return (
    <div className="space-y-6">
      <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("aboutTitle")}</h1>
      <div className="space-y-4">
        {SECTIONS.map(({ id, title, text }) => (
          <section key={id} aria-labelledby={`about-${id}`} className="rounded-2xl border border-border bg-card p-5">
            <h2 id={`about-${id}`} className="text-2xl font-bold">{t(title)}</h2>
            <p className="mt-2 max-w-[65ch] text-muted-foreground">{t(text)}</p>
          </section>
        ))}
        <section aria-labelledby="about-contact" className="rounded-2xl border border-border bg-card p-5">
          <h2 id="about-contact" className="text-2xl font-bold">{t("aboutContactTitle")}</h2>
          <a
            href="https://github.com/Zeenah-Yusuf/CivicSphere-AI4Elections-Hackathon/issues"
            target="_blank"
            rel="noopener noreferrer"
            className="mt-3 inline-flex min-h-14 items-center gap-2 rounded-xl border-2 border-primary px-4 py-3 font-bold text-primary underline"
          >
            {t("aboutContactLink")}<ExternalLink aria-hidden className="size-5 shrink-0" />
          </a>
        </section>
      </div>
    </div>
  );
}
