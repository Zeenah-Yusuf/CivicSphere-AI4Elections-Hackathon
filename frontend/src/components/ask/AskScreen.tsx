import { useEffect, useId, useRef, useState, type FormEvent } from "react";
import { useRequestFreshness, type RequestStamp } from "@/hooks/use-request-freshness";
import { useMutation } from "@tanstack/react-query";
import { Check, Edit3, History, Loader2, MapPin, Send } from "lucide-react";
import { ApiError, api } from "@/lib/api";
import type { AskResponse, VoiceAskResponse } from "@/lib/api-types";
import { useAppSettings } from "@/lib/app-settings";
import { requestHaptic } from "@/lib/haptics";
import type { MessageKey } from "@/lib/i18n";
import { Button } from "@/components/ui/button";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { AnswerCard } from "./AnswerCard";
import { HoldToTalkButton } from "./HoldToTalkButton";
import { takeAskMic } from "@/lib/help-match";
import { parseNextPage } from "@/lib/next-page";
import { NextPageButton } from "@/components/shell/NextPageButton";

const STARTERS: MessageKey[] = ["starter1", "starter2", "starter3", "starter4", "starter5"];
const MAX_RECENT = 5;

// Memory only: survives tab switches, cleared on reload.
let recentStore: string[] = [];

export function isSttDisabled(error: unknown): boolean {
  return error instanceof ApiError && error.status === 503 && JSON.stringify(error.body).includes("stt_disabled");
}

export function AskScreen() {
  const { t, lang, selectedUnitId } = useAppSettings();
  const { begin, isCurrent, invalidate } = useRequestFreshness(lang);
  const inputId = useId();
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const [text, setText] = useState("");
  const [recent, setRecent] = useState<string[]>(recentStore);
  const [result, setResult] = useState<AskResponse | null>(null);
  const [voiceResult, setVoiceResult] = useState<VoiceAskResponse | null>(null);
  const [voiceConfirmed, setVoiceConfirmed] = useState(false);
  const [voiceError, setVoiceError] = useState<MessageKey | null>(null);
  const [micReady] = useState(takeAskMic);

  const remember = (question: string) => {
    recentStore = [question, ...recentStore.filter((item) => item !== question)].slice(0, MAX_RECENT);
    setRecent(recentStore);
  };

  const ask = useMutation({
    mutationFn: ({ question, stamp }: { question: string; stamp: RequestStamp }) => api.ask({ text: question, language: stamp.language, ...(selectedUnitId ? { pu_id: selectedUnitId } : {}) }),
    onSuccess: (res, { stamp }) => {
      if (!isCurrent(stamp)) return;
      setResult(res);
      requestHaptic("success");
    },
  });

  const voice = useMutation({
    mutationFn: ({ audio, filename, stamp }: { audio: Blob; filename: string; stamp: RequestStamp }) => api.voiceAsk({
      audio,
      filename,
      language: stamp.language,
      ...(selectedUnitId ? { pu_id: selectedUnitId } : {}),
    }),
    onSuccess: (res, { stamp }) => {
      if (!isCurrent(stamp)) return;
      setVoiceResult(res);
      setVoiceConfirmed(!res.confirm_transcript);
      setResult(res.confirm_transcript ? null : res);
      if (res.transcript.trim()) remember(res.transcript.trim());
      requestHaptic("success");
    },
    onError: (error, { stamp }) => {
      if (!isCurrent(stamp)) return;
      setVoiceError(isSttDisabled(error) ? "voiceUnavailable" : error instanceof ApiError && error.status === 422 ? "voiceUnclear" : "voiceFailed");
      requestHaptic("error");
    },
  });

  const clearAnswer = () => {
    invalidate();
    setResult(null);
    setVoiceResult(null);
    setVoiceConfirmed(false);
    setVoiceError(null);
    ask.reset();
    voice.reset();
  };
  useEffect(() => { clearAnswer(); }, [lang]);

  const busy = ask.isPending || voice.isPending;

  const submit = (question: string) => {
    const cleaned = question.trim();
    if (!cleaned || busy) return;
    setText(cleaned);
    remember(cleaned);
    setResult(null);
    setVoiceResult(null);
    setVoiceConfirmed(false);
    setVoiceError(null);
    voice.reset();
    ask.mutate({ question: cleaned, stamp: begin() });
  };

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    submit(text);
  };

  const onAudio = (audio: Blob, filename: string) => {
    setResult(null);
    setVoiceResult(null);
    setVoiceConfirmed(false);
    setVoiceError(null);
    ask.reset();
    voice.mutate({ audio, filename, stamp: begin() });
  };

  const confirmTranscript = () => {
    if (!voiceResult) return;
    setVoiceConfirmed(true);
    setResult(voiceResult);
  };

  const editTranscript = () => {
    if (!voiceResult) return;
    setText(voiceResult.transcript);
    setVoiceResult(null);
    setVoiceConfirmed(false);
    setResult(null);
    voice.reset();
    requestAnimationFrame(() => {
      inputRef.current?.focus();
      inputRef.current?.setSelectionRange(inputRef.current.value.length, inputRef.current.value.length);
    });
  };

  return (
    <section aria-labelledby="page-title" className="space-y-6">
      <div>
        <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("askTitle")}</h1>
        <p className="mt-2 text-lg text-muted-foreground">{t("askIntro")}</p>
      </div>

      <HoldToTalkButton
        autoFocus={micReady}
        disabled={busy}
        processing={voice.isPending}
        onAudio={onAudio}
        onRecordingStart={clearAnswer}
        onUnavailable={() => setVoiceError("voiceUnavailable")}
        onError={(reason) => {
          setVoiceError(reason === "too_large" ? "voiceTooLarge" : "voiceFailed");
          requestHaptic("error");
        }}
      />

      <form onSubmit={onSubmit} className="space-y-3">
        <label htmlFor={inputId} className="block text-lg font-semibold">{t("askLabel")}</label>
        <textarea
          ref={inputRef}
          id={inputId}
          value={text}
          onChange={(event) => setText(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !event.shiftKey) {
              event.preventDefault();
              submit(text);
            }
          }}
          rows={3}
          maxLength={500}
          placeholder={t("askPlaceholder")}
          className="block w-full resize-y rounded-xl border-2 border-input bg-background p-4 text-xl placeholder:text-muted-foreground focus-visible:border-primary"
        />
        {selectedUnitId && (
          <p className="flex items-center gap-2 text-sm text-muted-foreground">
            <MapPin aria-hidden className="size-4" /> {t("askUnitNote")}: <strong>{selectedUnitId}</strong>
          </p>
        )}
        <Button variant="unstyled"
          type="submit"
          disabled={!text.trim() || busy}
          className="flex min-h-14 w-full items-center justify-center gap-2 rounded-xl bg-primary px-6 text-lg font-bold text-primary-foreground disabled:opacity-60 sm:w-auto"
        >
          {ask.isPending ? <Loader2 aria-hidden className="size-6 animate-spin" /> : <Send aria-hidden className="size-6" />}
          {ask.isPending ? t("askSending") : t("askSend")}
        </Button>
      </form>

      <div role="status" aria-live="polite" className="sr-only">
        {ask.isPending ? t("askSending") : voice.isPending ? t("voiceSending") : ""}
      </div>
      {voice.isPending && <p className="flex items-center justify-center gap-2 font-semibold text-primary"><Loader2 aria-hidden className="size-5 animate-spin" />{t("voiceSending")}</p>}

      {busy && <LoadingSkeleton label={voice.isPending ? t("voiceSending") : t("askSending")} />}
      {ask.isError && !result && (
        <div role="alert" className="space-y-3 rounded-xl border-2 border-danger-border bg-danger p-4 text-danger-foreground">
          <p className="font-semibold">{t("askFailed")}</p>
          <Button variant="outline" onClick={() => submit(ask.variables?.question ?? text)}>{t("retry")}</Button>
        </div>
      )}
      {voiceError && (
        <p role="alert" className="rounded-xl border-2 border-danger-border bg-danger p-4 font-semibold text-danger-foreground">{t(voiceError)}</p>
      )}

      {voiceResult && (
        <section aria-labelledby="transcript-heading" className="space-y-4 rounded-2xl border-2 border-primary bg-secondary p-5 text-secondary-foreground">
          <h2 id="transcript-heading" className="font-bold">{t("transcript")}</h2>
          <p className="text-xl leading-relaxed" lang={lang}>“{voiceResult.transcript}”</p>
          {voiceResult.stt_engine === "naijavox" && <p className="text-sm text-muted-foreground">{t("sttLocal")}</p>}
          {voiceResult.confirm_transcript && !voiceConfirmed && (
            <div className="space-y-3" aria-live="polite">
              <p className="text-xl font-bold">{t("heardCorrectly")}</p>
              <div className="grid gap-3 sm:grid-cols-2">
                <Button variant="unstyled" type="button" onClick={confirmTranscript} className="flex min-h-14 items-center justify-center gap-2 rounded-xl bg-primary px-5 text-lg font-bold text-primary-foreground">
                  <Check aria-hidden className="size-6" />{t("yes")}
                </Button>
                <Button variant="unstyled" type="button" onClick={editTranscript} className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-primary bg-background px-5 text-lg font-bold text-primary">
                  <Edit3 aria-hidden className="size-5" />{t("editTranscript")}
                </Button>
              </div>
            </div>
          )}
        </section>
      )}

      {result && <AnswerCard res={result} />}
      {result && (() => { const next = parseNextPage(result.next_page); return next ? <NextPageButton next={next} words={voiceResult?.transcript ?? ask.variables?.question ?? text} /> : null; })()}

      <div>
        <h2 className="mb-2 font-semibold">{t("askStarters")}</h2>
        <ul className="flex flex-wrap gap-2">
          {STARTERS.map((key) => (
            <li key={key}>
              <Button variant="unstyled"
                type="button"
                onClick={() => submit(t(key))}
                disabled={busy}
                className="min-h-12 rounded-full border-2 border-primary bg-secondary px-4 text-base font-semibold text-secondary-foreground hover:bg-primary hover:text-primary-foreground disabled:opacity-60"
              >
                {t(key)}
              </Button>
            </li>
          ))}
        </ul>
      </div>

      {recent.length > 0 && (
        <div>
          <h2 className="mb-2 flex items-center gap-2 font-semibold"><History aria-hidden className="size-5" />{t("recentQuestions")}</h2>
          <ul className="divide-y-2 divide-border rounded-xl border-2 border-border">
            {recent.map((question) => (
              <li key={question}>
                <Button variant="unstyled" type="button" onClick={() => submit(question)} disabled={busy} className="flex min-h-12 w-full items-center px-4 py-2 text-left hover:bg-muted">
                  <span className="sr-only">{t("askAgain")}: </span>{question}
                </Button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
