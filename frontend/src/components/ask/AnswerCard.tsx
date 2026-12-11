import { useEffect, useRef, useState } from "react";
import { Link } from "@tanstack/react-router";
import { BookOpen, ExternalLink, Languages, Megaphone, Pause, SearchCheck, Volume2, HelpCircle } from "lucide-react";
import type { AskResponse } from "@/lib/api-types";
import { audioUrl } from "@/lib/api";
import { useAppSettings } from "@/lib/app-settings";
import { AdvisoryList } from "./AdvisoryList";

function AudioButton({ path }: { path: string }) {
  const { t, readAnswersAloud } = useAppSettings();
  const ref = useRef<HTMLAudioElement>(null);
  const [playing, setPlaying] = useState(false);
  const [autoPlayBlocked, setAutoPlayBlocked] = useState(false);

  useEffect(() => {
    setPlaying(false);
    setAutoPlayBlocked(false);
    if (!readAnswersAloud || !ref.current) return;
    const attempt = ref.current.play();
    if (attempt) void attempt.catch(() => setAutoPlayBlocked(true));
  }, [path, readAnswersAloud]);

  const toggle = () => {
    if (playing) {
      ref.current?.pause();
      return;
    }
    setAutoPlayBlocked(false);
    const attempt = ref.current?.play();
    if (attempt) void attempt.catch(() => setAutoPlayBlocked(true));
  };

  return (
    <div className="space-y-2">
      <audio
        ref={ref}
        src={audioUrl(path)}
        preload={readAnswersAloud ? "auto" : "none"}
        onEnded={() => setPlaying(false)}
        onPause={() => setPlaying(false)}
        onPlay={() => {
          setPlaying(true);
          setAutoPlayBlocked(false);
        }}
      />
      <button
        type="button"
        onClick={toggle}
        className="flex min-h-14 w-full items-center justify-center gap-3 rounded-xl border-2 border-primary bg-secondary px-5 text-lg font-bold text-secondary-foreground sm:w-auto"
      >
        {playing ? <Pause aria-hidden className="size-6" /> : <Volume2 aria-hidden className="size-6" />}
        {playing ? t("stopAudio") : t("playAudio")}
      </button>
      {autoPlayBlocked && <p role="status" className="text-sm text-muted-foreground">{t("audioAutoBlocked")}</p>}
    </div>
  );
}

export function AnswerCard({ res }: { res: AskResponse }) {
  const { t } = useAppSettings();
  const cardBase = "space-y-4 rounded-2xl border-2 p-5";

  return (
    <section aria-labelledby="answer-heading" aria-live="polite" className="space-y-4">
      <AdvisoryList advisories={res.advisories ?? []} />

      {res.status === "answered" && (
        <article className={`${cardBase} border-primary bg-card`}>
          <h2 id="answer-heading" className="text-sm font-bold uppercase tracking-wide text-primary">{t("answerHeading")}</h2>
          {res.answer_review_status === "draft_needs_review" && (
            <p className="flex items-start gap-2 rounded-lg border-2 border-warning-border bg-warning px-3 py-2 font-semibold text-warning-foreground">
              <Languages aria-hidden className="mt-0.5 size-5 shrink-0" />
              {t("draftTranslation")}
            </p>
          )}
          <p className="text-xl leading-relaxed sm:text-2xl" lang={res.answer_language}>{res.text}</p>
          {res.audio_url && <AudioButton path={res.audio_url} />}
          <div className="rounded-xl border-2 border-border bg-muted p-4">
            <h3 className="flex items-center gap-2 font-bold"><BookOpen aria-hidden className="size-5" />{t("source")}</h3>
            <p className="mt-1">{res.citation ?? "—"}</p>
            {res.source_date && (
              <p className="mt-1 text-sm text-muted-foreground">
                {t("sourceDate")}: <time dateTime={res.source_date}>{res.source_date}</time>
              </p>
            )}
          </div>
        </article>
      )}

      {res.status === "abstained" && (
        <article className={`${cardBase} border-border bg-muted`}>
          <h2 id="answer-heading" className="flex items-center gap-2 text-lg font-bold"><HelpCircle aria-hidden className="size-6" />{t("abstainedHeading")}</h2>
          <p className="text-lg leading-relaxed" lang={res.answer_language}>{res.text}</p>
          {res.audio_url && <AudioButton path={res.audio_url} />}
          <a
            href="https://cvr.inecnigeria.org"
            target="_blank"
            rel="noopener noreferrer"
            className="flex min-h-14 items-center justify-center gap-2 rounded-xl bg-primary px-5 text-lg font-bold text-primary-foreground"
          >
            {t("openInec")} <ExternalLink aria-hidden className="size-5" />
          </a>
          {res.abstain_reason && (
            <details className="text-sm text-muted-foreground">
              <summary className="tap-target cursor-pointer justify-start font-semibold">{t("why")}</summary>
              <p className="pb-1">{res.abstain_reason.replace(/_/g, " ")}</p>
            </details>
          )}
        </article>
      )}

      {res.status === "handoff" && (
        <article className={`${cardBase} border-accent bg-card`}>
          <h2 id="answer-heading" className="text-lg font-bold">{t("handoffHeading")}</h2>
          {!res.next_page && <div className="grid gap-3 sm:grid-cols-2">
            {res.module !== "observe" && (
              <Link to="/rumours" className="flex min-h-14 items-center justify-center gap-2 rounded-xl bg-primary px-5 text-lg font-bold text-primary-foreground">
                <SearchCheck aria-hidden className="size-6" />{t("handoffClaim")}
              </Link>
            )}
            {res.module !== "claim" && (
              <Link to="/report" className="flex min-h-14 items-center justify-center gap-2 rounded-xl bg-primary px-5 text-lg font-bold text-primary-foreground">
                <Megaphone aria-hidden className="size-6" />{t("handoffObserve")}
              </Link>
            )}
          </div>}
        </article>
      )}
    </section>
  );
}
