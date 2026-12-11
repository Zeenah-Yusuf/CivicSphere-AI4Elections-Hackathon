import { useEffect, useMemo, useRef, useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useNavigate } from "@tanstack/react-router";
import { ArrowLeft, Check, Loader2, MapPin, Megaphone, MessageCircleQuestion, ReceiptText, RotateCcw, Search, SearchCheck, X, type LucideIcon } from "lucide-react";
import { ApiError, api } from "@/lib/api";
import type { VoiceTranscribeResponse } from "@/lib/api-types";
import { useAppSettings } from "@/lib/app-settings";
import { matchOption, requestAskMic, saveHelpChoice, type HelpAction } from "@/lib/help-match";
import type { MessageKey } from "@/lib/i18n";
import { speak, stopSpeaking } from "@/lib/speech";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { Button } from "@/components/ui/button";
import { HoldToTalkButton } from "@/components/ask/HoldToTalkButton";
import { AnswerCard } from "@/components/ask/AnswerCard";
import { NextPageButton } from "@/components/shell/NextPageButton";
import { parseNextPage } from "@/lib/next-page";
import type { AskResponse } from "@/lib/api-types";
import { useRequestFreshness, type RequestStamp } from "@/hooks/use-request-freshness";

const TOTAL = 4;
const ACTIONS: { id: HelpAction; label: MessageKey; icon: LucideIcon; to: "/unit" | "/ask" | "/report" | "/rumours" | "/receipts" }[] = [
  { id: "unit", label: "helpActUnit", icon: MapPin, to: "/unit" },
  { id: "ask", label: "helpActAsk", icon: MessageCircleQuestion, to: "/ask" },
  { id: "report", label: "helpActReport", icon: Megaphone, to: "/report" },
  { id: "rumour", label: "helpActRumour", icon: SearchCheck, to: "/rumours" },
  { id: "track", label: "helpActTrack", icon: ReceiptText, to: "/receipts" },
];
const QUESTION: Record<number, MessageKey> = { 1: "helpGreeting", 2: "helpStateQ", 3: "helpLgaQ", 4: "helpActionQ" };

export function HelpScreen() {
  const { t, lang, readAnswersAloud } = useAppSettings();
  const { begin, isCurrent, invalidate } = useRequestFreshness(lang);
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [state, setState] = useState("");
  const [lga, setLga] = useState("");
  const [filter, setFilter] = useState("");
  const [heard, setHeard] = useState<string | null>(null);
  const [voiceTranscript, setVoiceTranscript] = useState<VoiceTranscribeResponse | null>(null);
  const [noMatch, setNoMatch] = useState(false);
  const [voiceMsg, setVoiceMsg] = useState<MessageKey | null>(null);
  const [answer, setAnswer] = useState<AskResponse | null>(null);
  const headingRef = useRef<HTMLHeadingElement>(null);

  const states = useQuery({ queryKey: ["geo", "states"], queryFn: api.states, staleTime: Infinity, enabled: step >= 2 });
  const lgas = useQuery({ queryKey: ["geo", "lgas", state], queryFn: () => api.lgas(state), staleTime: Infinity, enabled: !!state });

  const question = t(QUESTION[step] ?? "helpGreeting");
  const options: string[] = useMemo(() => {
    if (step === 1) return [t("helpStart")];
    if (step === 2) return states.data?.items ?? [];
    if (step === 3) return lgas.data?.items ?? [];
    return ACTIONS.map((a) => t(a.label));
  }, [step, states.data, lgas.data, t]);
  const visible = step >= 2 && step <= 3 && filter.trim()
    ? options.filter((o) => o.toLowerCase().includes(filter.trim().toLowerCase()))
    : options;

  const readAloud = () => { if (readAnswersAloud) speak(question, lang); };
  useEffect(() => {
    headingRef.current?.focus();
    readAloud();
    return stopSpeaking;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [step, lang]);

  const resetVoice = () => { invalidate(); setHeard(null); setNoMatch(false); setVoiceMsg(null); setVoiceTranscript(null); setAnswer(null); askQ.reset(); transcribe.reset(); };

  const choose = (option: string) => {
    resetVoice();
    setFilter("");
    if (step === 1) setStep(2);
    else if (step === 2) { setState(option); setLga(""); setStep(3); }
    else if (step === 3) { setLga(option); setStep(4); }
    else {
      const action = ACTIONS.find((a) => t(a.label) === option);
      if (!action) return;
      saveHelpChoice({ state, lga, action: action.id });
      if (action.id === "ask") requestAskMic();
      void navigate({ to: action.to });
    }
  };

  const back = () => { resetVoice(); setFilter(""); setStep((s) => Math.max(1, s - 1)); };

  const askQ = useMutation({
    mutationFn: ({ question, stamp }: { question: string; stamp: RequestStamp }) => api.ask({ text: question, language: stamp.language }),
    onSuccess: (res, { stamp }) => { if (isCurrent(stamp)) setAnswer(res); },
    onError: (_error, { stamp }) => { if (isCurrent(stamp)) setNoMatch(true); },
  });

  const transcribe = useMutation({
    mutationFn: ({ audio, filename, stamp }: { audio: Blob; filename: string; stamp: RequestStamp }) => api.voiceTranscribe({ audio, filename, language: stamp.language }),
    onSuccess: (res, { stamp }) => {
      if (!isCurrent(stamp)) return;
      setVoiceTranscript(res);
      const match = matchOption(res.transcript ?? "", options);
      setHeard(match);
      const said = (res.transcript ?? "").trim();
      if (match) { if (readAnswersAloud) speak(`${t("helpDidYouSay")} ${match}?`, lang); return; }
      if (!said) { setNoMatch(true); if (readAnswersAloud) speak(t("helpTapOne"), lang); return; }
      if (readAnswersAloud) speak(`${t("helpDidYouSay")} ${said}?`, lang);
      // No fixed option matched: offer next_page, or answer the spoken question.
      if (!parseNextPage(res.next_page)) askQ.mutate({ question: said, stamp: begin() });
    },
    onError: (error, { stamp }) => { if (isCurrent(stamp)) setVoiceMsg(error instanceof ApiError && error.status === 503 ? "voiceUnavailable" : error instanceof ApiError && error.status === 413 ? "voiceTooLarge" : "voiceUnclear"); },
  });

  useEffect(() => { resetVoice(); }, [lang]);

  const loading = (step === 2 && states.isPending) || (step === 3 && lgas.isPending);
  const failed = (step === 2 && states.isError) || (step === 3 && lgas.isError);

  return (
    <section aria-labelledby="help-q" className="space-y-6">
      <p className="text-lg font-bold text-primary">{t("helpStep")} {step} {t("helpOf")} {TOTAL}</p>
      <div className="h-3 overflow-hidden rounded-full bg-border" aria-hidden>
        <div className="h-full rounded-full bg-primary" style={{ width: `${(step / TOTAL) * 100}%` }} />
      </div>
      <h1 id="help-q" ref={headingRef} tabIndex={-1} className="text-2xl font-bold leading-snug outline-hidden">{question}</h1>

      <div className="grid grid-cols-2 gap-3">
        <Button variant="unstyled" type="button" onClick={back} disabled={step === 1} className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-primary px-4 text-lg font-bold text-primary disabled:opacity-40">
          <ArrowLeft aria-hidden className="size-6" />{t("helpBack")}
        </Button>
        <Button variant="unstyled" type="button" onClick={() => { if (!speak(question, lang)) headingRef.current?.focus(); }} className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-primary px-4 text-lg font-bold text-primary">
          <RotateCcw aria-hidden className="size-6" />{t("helpRepeat")}
        </Button>
      </div>

      {(step === 2 || step === 3) && options.length > 8 && (
        <label className="block w-full">
          <span className="mb-1 flex items-center gap-2 text-lg font-semibold"><Search aria-hidden className="size-5" />{t("helpSearch")}</span>
          <input value={filter} onChange={(e) => setFilter(e.target.value)} className="min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-xl" />
        </label>
      )}

      {loading && <LoadingSkeleton />}
      {failed && <p role="alert" className="text-lg">{t("loadFailed")} <Button variant="unstyled" type="button" onClick={() => void (step === 2 ? states.refetch() : lgas.refetch())} className="tap-target rounded-lg px-2 font-bold underline">{t("retry")}</Button></p>}

      {!loading && !failed && visible.length === 0 && <p role="status" className="rounded-xl bg-muted p-4">{t("noSearchResults")}</p>}

      {voiceTranscript && (
        <section aria-labelledby="help-transcript" className="space-y-2">
          <h2 id="help-transcript" className="font-bold">{t("transcript")}</h2>
          <p lang={lang} className="text-xl">“{voiceTranscript.transcript}”</p>
          {voiceTranscript.stt_engine === "naijavox" && <p className="text-sm text-muted-foreground">{t("sttLocal")}</p>}
        </section>
      )}
      {voiceTranscript && !heard && voiceTranscript.transcript.trim() && (() => {
        const said = voiceTranscript.transcript.trim();
        const next = parseNextPage(voiceTranscript.next_page);
        const saveChoice = () => { if (state && lga) saveHelpChoice({ state, lga, action: "unit" }); };
        const answerNext = answer ? parseNextPage(answer.next_page) : null;
        return (
          <div className="space-y-4">
            <p role="status" className="text-2xl font-bold">{t("helpDidYouSay")} “{said}”?</p>
            {next && <NextPageButton next={next} words={said} onBeforeGo={saveChoice} />}
            {askQ.isPending && <LoadingSkeleton />}
            {answer && <AnswerCard res={answer} />}
            {answerNext && <NextPageButton next={answerNext} words={said} onBeforeGo={saveChoice} />}
          </div>
        );
      })()}
      {heard && (
        <div role="alert" className="space-y-3 rounded-2xl border-2 border-primary bg-secondary p-5 text-secondary-foreground">
          <p className="text-2xl font-bold">{t("helpDidYouSay")} “{heard}”?</p>
          <div className="grid grid-cols-2 gap-3">
            <Button variant="unstyled" type="button" onClick={() => choose(heard)} className="flex min-h-14 items-center justify-center gap-2 rounded-xl bg-primary text-lg font-bold text-primary-foreground"><Check aria-hidden className="size-6" />{t("yes")}</Button>
            <Button variant="unstyled" type="button" onClick={resetVoice} className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-primary bg-background text-lg font-bold text-primary"><X aria-hidden className="size-6" />{t("no")}</Button>
          </div>
        </div>
      )}
      {noMatch && <p role="alert" className="rounded-xl border-2 border-warning-border bg-warning p-4 text-xl font-bold text-warning-foreground">{t("helpTapOne")}</p>}
      {voiceMsg && <p role="alert" className="rounded-xl border-2 border-danger-border bg-danger p-4 text-lg font-semibold text-danger-foreground">{t(voiceMsg)}</p>}

      <ul className={`grid gap-3 ${step === 4 || step === 1 ? "" : "sm:grid-cols-2"}`}>
        {visible.map((o) => {
          const Icon = step === 4 ? ACTIONS.find((a) => t(a.label) === o)?.icon : undefined;
          return (
            <li key={o}>
              <Button variant="unstyled" type="button" onClick={() => choose(o)} className="flex min-h-16 w-full items-center gap-3 rounded-2xl border-2 border-primary bg-card px-5 py-3 text-left text-xl font-bold hover:bg-secondary">
                {Icon && <Icon aria-hidden className="size-8 shrink-0 text-primary" />}{o}
              </Button>
            </li>
          );
        })}
      </ul>

      {transcribe.isPending && <p role="status" className="flex items-center justify-center gap-2 font-semibold text-primary"><Loader2 aria-hidden className="size-5 animate-spin" />{t("voiceSending")}</p>}
      <HoldToTalkButton
        disabled={transcribe.isPending || options.length === 0}
        processing={transcribe.isPending}
        onRecordingStart={resetVoice}
        onAudio={(audio, filename) => { resetVoice(); transcribe.mutate({ audio, filename, stamp: begin() }); }}
        onUnavailable={() => setVoiceMsg("voiceUnavailable")}
        onError={(r) => setVoiceMsg(r === "too_large" ? "voiceTooLarge" : "voiceUnclear")}
      />
    </section>
  );
}
