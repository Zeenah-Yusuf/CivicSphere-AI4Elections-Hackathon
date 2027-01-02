import { useId, useState, type FormEvent } from "react";
import { Link } from "@tanstack/react-router";
import { useMutation } from "@tanstack/react-query";
import { BookOpen, ChevronDown, ChevronUp, ExternalLink, Loader2, Scale, Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { api } from "@/lib/api";
import type { LawSearchResponse, LawSectionResult } from "@/lib/api-types";
import { useAppSettings } from "@/lib/app-settings";
import { markMatched, pdfLink } from "@/lib/law";

const MAX = 500;

function SectionCard({ r, pdfUrl }: { r: LawSectionResult; pdfUrl: string }) {
  const { t } = useAppSettings();
  const [open, setOpen] = useState(false);
  const paras = markMatched(r.text, r.matched);
  const shown = open ? paras : paras.filter((p) => p.matched);
  const bodyId = useId();
  return (
    <li className="space-y-3 rounded-2xl border-2 border-border bg-card p-5">
      <p className="inline-flex items-center gap-2 rounded-full bg-muted px-3 py-1 text-sm font-semibold">
        <Scale aria-hidden className="size-4" />{t("lawOfficialText")}
      </p>
      <h2 className="text-2xl font-bold">
        {t("lawSection")} {r.section}: {r.title}
      </h2>
      {r.part && <p className="text-muted-foreground">{r.doc} · {r.part}</p>}
      {!open && <p className="font-semibold">{t("lawMatched")}</p>}
      <div id={bodyId} lang="en" className="space-y-2 text-lg leading-relaxed">
        {(shown.length ? shown : paras).map((p, i) => (
          <p key={i} className={open && p.matched ? "rounded-lg bg-accent/20 p-2" : undefined}>{p.text}</p>
        ))}
      </div>
      <div className="flex flex-wrap gap-3">
        {paras.length > shown.length || open ? (
          <Button variant="unstyled" type="button" aria-expanded={open} aria-controls={bodyId} onClick={() => setOpen((o) => !o)}
            className="flex min-h-12 items-center gap-2 rounded-xl border-2 border-primary px-4 font-bold text-primary">
            {open ? <ChevronUp aria-hidden className="size-5" /> : <ChevronDown aria-hidden className="size-5" />}
            {open ? t("lawHideFull") : t("lawShowFull")}
          </Button>
        ) : null}
        <a href={pdfLink(pdfUrl, r.page)} target="_blank" rel="noopener noreferrer"
          className="inline-flex min-h-12 items-center gap-2 rounded-xl px-2 font-semibold underline">
          {t("lawOpenPdf")}{r.page ? `, ${t("lawPage")} ${r.page}` : ""} <ExternalLink aria-hidden className="size-4" />
        </a>
      </div>
    </li>
  );
}

function Results({ res, onReset }: { res: LawSearchResponse; onReset: () => void }) {
  const { t } = useAppSettings();
  const message = res.status === "refused" ? t("lawRefused") : res.status === "found" ? null : t("lawNone");
  return (
    <section aria-live="polite" aria-label={t("lawTitle")} className="space-y-4">
      {message && <p role="status" className="rounded-xl border-2 border-border bg-muted p-4 text-lg font-semibold">{message}</p>}
      {res.results.length > 0 && (
        <ul className="space-y-4">
          {res.results.map((r) => <SectionCard key={`${r.doc}-${r.section}`} r={r} pdfUrl={res.pdf_url} />)}
        </ul>
      )}
      <p className="text-muted-foreground">
        {t("lawAskInstead")} <Link to="/ask" className="font-semibold underline">{t("tabAsk")}</Link>
      </p>
      <div className="flex flex-wrap gap-3">
        <Button variant="unstyled" type="button" onClick={onReset}
          className="flex min-h-12 items-center justify-center rounded-xl border-2 border-primary px-4 font-bold text-primary">{t("lawSearchAgain")}</Button>
        <a href={res.pdf_url} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-12 items-center gap-2 px-2 font-semibold underline">
          <BookOpen aria-hidden className="size-5" />{t("lawOpenPdf")}
        </a>
      </div>
    </section>
  );
}

export function LawScreen() {
  const { t, lang } = useAppSettings();
  const id = useId();
  const [text, setText] = useState("");
  const search = useMutation({ mutationFn: () => api.lawSearch({ text: text.trim(), language: lang }) });
  const onSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (text.trim() && !search.isPending) search.mutate();
  };
  const reset = () => { search.reset(); setText(""); };

  return (
    <section aria-labelledby="page-title" className="space-y-6">
      <div>
        <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("lawTitle")}</h1>
        <p className="mt-2 text-lg text-muted-foreground">{t("lawIntro")}</p>
        <p className="mt-1 text-muted-foreground">{t("lawEnglishOnly")}</p>
      </div>

      {search.data ? <Results res={search.data} onReset={reset} /> : (
        <form onSubmit={onSubmit} className="space-y-4">
          <div className="space-y-1">
            <label htmlFor={id} className="block text-lg font-semibold">{t("lawQuestionLabel")}</label>
            <p id={`${id}-hint`} className="text-muted-foreground">{t("lawQuestionHint")}</p>
            <textarea id={id} required rows={3} maxLength={MAX} value={text} onChange={(e) => setText(e.target.value)}
              aria-describedby={`${id}-hint`} className="block w-full rounded-xl border-2 border-input bg-background p-4 text-lg" />
          </div>
          <Button variant="unstyled" type="submit" disabled={!text.trim() || search.isPending}
            className="flex min-h-14 w-full items-center justify-center gap-2 rounded-xl bg-primary px-6 text-lg font-bold text-primary-foreground disabled:opacity-60 sm:w-auto">
            {search.isPending ? <Loader2 aria-hidden className="size-6 animate-spin" /> : <Search aria-hidden className="size-6" />}{t("lawSearch")}
          </Button>
          {search.isPending && <LoadingSkeleton />}
          {search.isError && (
            <div role="alert" className="space-y-3 rounded-xl border-2 border-danger-border bg-danger p-4 text-danger-foreground">
              <p className="font-semibold">{t("lawFailed")}</p>
              <Button variant="outline" onClick={() => search.mutate()}>{t("retry")}</Button>
            </div>
          )}
        </form>
      )}
    </section>
  );
}
