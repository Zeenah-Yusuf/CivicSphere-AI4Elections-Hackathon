import { ReviewerPhotos } from "./ReviewerPhotos";
import { useCallback, useEffect, useId, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  AlertTriangle,
  Check,
  ChevronRight,
  ClipboardCheck,
  FileCheck2,
  Flag,
  KeyRound,
  Loader2,
  RefreshCw,
  ScanSearch,
  ShieldAlert,
  ShieldCheck,
  X,
} from "lucide-react";
import { ApiError, api, setAdminKey } from "@/lib/api";
import type {
  QueueItem,
  QueueModule,
  ResolveRequest,
  ResultCheckRequest,
  ResultCheckResponse,
  ResultFlag,
  ResultScanResponse,
} from "@/lib/api-types";
import { useAppSettings } from "@/lib/app-settings";
import type { MessageKey } from "@/lib/i18n";
import { requestHaptic } from "@/lib/haptics";
import { Button } from "@/components/ui/button";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { ReportsSection } from "./ReportsSection";
import {
  Drawer,
  DrawerContent,
  DrawerDescription,
  DrawerHeader,
  DrawerTitle,
} from "@/components/ui/drawer";

const MODULES: QueueModule[] = ["claim", "result", "observe"];
const MODULE_LABELS: Record<QueueModule, MessageKey> = {
  claim: "moduleClaim",
  result: "moduleResult",
  observe: "moduleObserve",
};
const STATUSES = ["open", "resolved"] as const;
type QueueStatus = (typeof STATUSES)[number];
const STATUS_LABELS: Record<QueueStatus, MessageKey> = {
  open: "statusOpen",
  resolved: "handledTabTitle",
};
const DECISIONS: { decision: ResolveRequest["decision"]; label: MessageKey; icon: typeof Check }[] = [
  { decision: "confirmed", label: "confirmDecision", icon: Check },
  { decision: "dismissed", label: "dismissDecision", icon: X },
  { decision: "needs_followup", label: "needsFollowup", icon: Flag },
];

const isAuthError = (error: unknown) => error instanceof ApiError && error.status === 401;
const priorityPercent = (priority: number) => Math.round(Math.min(1, Math.max(0, priority)) * 100);
const metric = (value: number | undefined) => typeof value === "number" ? value.toLocaleString() : "—";

export function PriorityBar({ value }: { value: number }) {
  const { t } = useAppSettings();
  const id = useId();
  const pct = priorityPercent(value);
  return (
    <div className="w-full">
      <p id={id} className="mb-1 text-sm font-semibold">{t("priority")}: {pct}%</p>
      <div
        role="meter"
        aria-labelledby={id}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={pct}
        className="h-3 overflow-hidden rounded-full border-2 border-border bg-muted"
      >
        <div className="h-full bg-accent" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

function SectionHeading({ id, icon: Icon, title, intro }: { id: string; icon: typeof Check; title: string; intro: string }) {
  return (
    <div className="flex items-start gap-3">
      <Icon aria-hidden className="mt-1 size-7 shrink-0 text-primary" />
      <div>
        <h2 id={id} className="text-2xl font-bold">{title}</h2>
        <p className="mt-1 text-muted-foreground">{intro}</p>
      </div>
    </div>
  );
}

function QueryError({ onRetry }: { onRetry: () => void }) {
  const { t } = useAppSettings();
  return (
    <div role="alert" className="rounded-xl border-2 border-danger-border bg-danger p-4 text-danger-foreground">
      <p className="font-semibold">{t("loadFailed")}</p>
      <Button variant="unstyled" type="button" onClick={onRetry} className="mt-2 min-h-12 rounded-xl border-2 border-danger-border bg-background px-4 font-bold text-foreground">
        {t("retry")}
      </Button>
    </div>
  );
}

function QueueSection({ onAuthError }: { onAuthError: () => void }) {
  const { t } = useAppSettings();
  const queryClient = useQueryClient();
  const [module, setModule] = useState<QueueModule | "all">("all");
  const [status, setStatus] = useState<QueueStatus>("open");
  const [selected, setSelected] = useState<QueueItem | null>(null);
  const [note, setNote] = useState("");
  const [saved, setSaved] = useState(false);
  const statusId = useId();
  const noteId = useId();

  const queue = useQuery({
    queryKey: ["reviewer", "queue", module, status],
    queryFn: () => api.queue({ status, ...(module === "all" ? {} : { module }), limit: 50 }),
    retry: (count, error) => !isAuthError(error) && count < 1,
  });

  useEffect(() => {
    if (isAuthError(queue.error)) onAuthError();
  }, [queue.error, onAuthError]);

  const resolve = useMutation({
    mutationFn: (decision: ResolveRequest["decision"]) => {
      if (!selected) throw new Error("No queue item selected");
      return api.resolveQueueItem(selected.id, {
        decision,
        ...(note.trim() ? { note: note.trim() } : {}),
      });
    },
    onSuccess: () => {
      requestHaptic("success");
      setSelected(null);
      setNote("");
      setSaved(true);
      void queryClient.invalidateQueries({ queryKey: ["reviewer", "queue"] });
      void queryClient.invalidateQueries({ queryKey: ["reviewer", "shield"] });
    },
    onError: (error) => {
      if (isAuthError(error)) onAuthError();
    },
  });

  const counts = queue.data?.open_by_module ?? {};
  const allCount = MODULES.reduce((sum, item) => sum + (counts[item] ?? 0), 0);
  const openItem = (item: QueueItem) => {
    setSelected(item);
    setNote("");
    setSaved(false);
    resolve.reset();
  };

  return (
    <section aria-labelledby="queue-heading" className="space-y-5 rounded-2xl border-2 border-border bg-card p-4 sm:p-5">
      <SectionHeading id="queue-heading" icon={ClipboardCheck} title={t("queueTitle")} intro={t("queueIntro")} />

      <div>
        <p className="mb-2 font-semibold">{t("module")}</p>
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-4" aria-label={t("queueModuleFilter")}>
          <Button variant="unstyled"
            type="button"
            aria-pressed={module === "all"}
            onClick={() => setModule("all")}
            className="min-h-12 rounded-xl border-2 border-input px-2 font-semibold aria-pressed:border-primary aria-pressed:bg-primary aria-pressed:text-primary-foreground"
          >
            {t("allModules")} ({allCount})
          </Button>
          {MODULES.map((item) => (
            <Button variant="unstyled"
              key={item}
              type="button"
              aria-pressed={module === item}
              onClick={() => setModule(item)}
              className="min-h-12 rounded-xl border-2 border-input px-2 font-semibold aria-pressed:border-primary aria-pressed:bg-primary aria-pressed:text-primary-foreground"
            >
              {t(MODULE_LABELS[item])} ({counts[item] ?? 0})
            </Button>
          ))}
        </div>
      </div>

      <div>
        <label htmlFor={statusId} className="mb-1 block font-semibold">{t("queueStatus")}</label>
        <select
          id={statusId}
          value={status}
          onChange={(event) => setStatus(event.target.value as QueueStatus)}
          className="min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-lg sm:max-w-xs"
        >
          {STATUSES.map((item) => <option key={item} value={item}>{t(STATUS_LABELS[item])}</option>)}
        </select>
      </div>

      {saved && <p role="status" className="rounded-xl border-2 border-primary bg-secondary p-3 font-semibold text-secondary-foreground">{t("resolveSaved")}</p>}
      {queue.isPending && <LoadingSkeleton />}
      {queue.isError && <QueryError onRetry={() => void queue.refetch()} />}
      {queue.data && !queue.isError && (
        queue.data.items.length ? (
          <ul className="space-y-3" aria-live="polite">
            {queue.data.items.map((item) => (
              <li key={item.id} className="space-y-3 rounded-xl border-2 border-border bg-background p-4">
                <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
                  <h3 className="text-lg font-bold">#{item.id}</h3>
                  <span className="rounded-full bg-secondary px-3 py-1 text-sm font-bold text-secondary-foreground">{t(MODULE_LABELS[item.module])}</span>
                  <span className="text-sm text-muted-foreground">{item.pu_id}</span>
                </div>
                <p>{item.summary}</p>
                <PriorityBar value={item.priority} />
                <Button variant="unstyled"
                  type="button"
                  onClick={() => openItem(item)}
                  aria-label={`${t("openQueueItem")} ${item.id}`}
                  className="flex min-h-12 w-full items-center justify-center gap-2 rounded-xl border-2 border-primary px-4 font-bold text-primary sm:w-auto"
                >
                  {t("openQueueItem")}<ChevronRight aria-hidden className="size-5" />
                </Button>
              </li>
            ))}
          </ul>
        ) : <p className="rounded-xl bg-muted p-4 text-muted-foreground">{t("queueEmpty")}</p>
      )}

      <Drawer open={selected !== null} onOpenChange={(open) => { if (!open && !resolve.isPending) setSelected(null); }}>
        <DrawerContent className="max-h-[90dvh] overflow-y-auto px-4 pb-8">
          {selected && (
            <div className="mx-auto w-full max-w-2xl">
              <DrawerHeader className="px-0 text-left">
                <DrawerTitle className="text-2xl">{t("queueItemTitle")} #{selected.id}</DrawerTitle>
                <DrawerDescription className="text-base">{t(MODULE_LABELS[selected.module])} · {selected.pu_id}</DrawerDescription>
              </DrawerHeader>
              <div className="space-y-5">
                <p className="text-lg">{selected.summary}</p>
                <ReviewerPhotos item={selected} />
                <PriorityBar value={selected.priority} />
                <div>
                  <label htmlFor={noteId} className="block text-lg font-semibold">{t("reviewerNote")}</label>
                  <p id={`${noteId}-hint`} className="mb-2 text-muted-foreground">{t("reviewerNoteHint")}</p>
                  <textarea
                    id={noteId}
                    rows={4}
                    maxLength={1000}
                    value={note}
                    onChange={(event) => setNote(event.target.value)}
                    aria-describedby={`${noteId}-hint`}
                    className="w-full rounded-xl border-2 border-input bg-background p-4 text-lg"
                  />
                </div>
                {resolve.isError && (
                  <p role="alert" className="rounded-xl border-2 border-danger-border bg-danger p-4 font-semibold text-danger-foreground">
                    {isAuthError(resolve.error) ? t("reviewerKeyRejected") : t("resolveFailed")}
                  </p>
                )}
                <div className="grid gap-3 sm:grid-cols-3">
                  {DECISIONS.map(({ decision, label, icon: Icon }) => (
                    <Button variant="unstyled"
                      key={decision}
                      type="button"
                      disabled={resolve.isPending}
                      onClick={() => resolve.mutate(decision)}
                      className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-primary bg-background px-3 font-bold text-primary disabled:opacity-60"
                    >
                      {resolve.isPending && resolve.variables === decision ? <Loader2 aria-hidden className="size-5 animate-spin" /> : <Icon aria-hidden className="size-5" />}
                      {t(label)}
                    </Button>
                  ))}
                </div>
                <Button variant="unstyled"
                  type="button"
                  disabled={resolve.isPending}
                  onClick={() => setSelected(null)}
                  className="min-h-12 w-full rounded-xl px-4 font-semibold underline"
                >
                  {t("close")}
                </Button>
              </div>
            </div>
          )}
        </DrawerContent>
      </Drawer>
    </section>
  );
}

function BenignExplanations({ items }: { items: string[] }) {
  const { t } = useAppSettings();
  return (
    <div className="mt-2 rounded-lg bg-muted p-3">
      <h4 className="font-bold">{t("benignExplanations")}</h4>
      {items.length ? (
        <ul className="mt-1 list-disc space-y-1 pl-5">
          {items.map((item, index) => <li key={`${index}-${item}`}>{item}</li>)}
        </ul>
      ) : <p className="mt-1 text-muted-foreground">{t("noBenignExplanations")}</p>}
    </div>
  );
}

function CheckedFlags({ result }: { result: ResultCheckResponse }) {
  const { t } = useAppSettings();
  return (
    <div className="space-y-3" aria-live="polite">
      <h3 className="text-xl font-bold">{t("singleResultFlags")}</h3>
      {result.flags.length ? (
        <ul className="space-y-3">
          {result.flags.map((flag, index) => (
            <li key={`${index}-${flag.rule}`} className="rounded-xl border-2 border-warning-border bg-warning p-4 text-warning-foreground">
              <div className="flex flex-wrap items-center gap-2">
                <Flag aria-hidden className="size-5" />
                <h4 className="text-lg font-bold">{flag.rule}</h4>
                <span className="rounded-full border-2 border-warning-border px-2 py-0.5 text-sm font-bold">{t("priority")}: {flag.priority}</span>
              </div>
              <p className="mt-2">{flag.explanation}</p>
              <BenignExplanations items={flag.benign_explanations} />
            </li>
          ))}
        </ul>
      ) : <p className="rounded-xl bg-secondary p-4 font-semibold text-secondary-foreground">{t("noFlagsForSheet")}</p>}
      {result.note && <p className="rounded-xl bg-muted p-3">{result.note}</p>}
    </div>
  );
}

type ResultFormState = Record<keyof ResultCheckRequest, string>;
const EMPTY_RESULT_FORM: ResultFormState = {
  registered_voters: "",
  accredited_voters: "",
  votes_a: "",
  votes_b: "",
  votes_c: "",
  votes_d: "",
  votes_e: "",
  rejected_votes: "",
};
const RESULT_FIELDS: { key: keyof ResultCheckRequest; label: MessageKey }[] = [
  { key: "registered_voters", label: "registeredVoters" },
  { key: "accredited_voters", label: "accreditedVoters" },
  { key: "votes_a", label: "votesA" },
  { key: "votes_b", label: "votesB" },
  { key: "votes_c", label: "votesC" },
  { key: "votes_d", label: "votesD" },
  { key: "votes_e", label: "votesE" },
  { key: "rejected_votes", label: "rejectedVotes" },
];

function resultRequest(form: ResultFormState): ResultCheckRequest {
  return {
    registered_voters: Number(form.registered_voters),
    accredited_voters: Number(form.accredited_voters),
    votes_a: Number(form.votes_a),
    votes_b: Number(form.votes_b),
    votes_c: Number(form.votes_c),
    votes_d: Number(form.votes_d),
    votes_e: Number(form.votes_e),
    rejected_votes: Number(form.rejected_votes),
  };
}

function ResultSection({ onAuthError }: { onAuthError: () => void }) {
  const { t } = useAppSettings();
  const queryClient = useQueryClient();
  const [form, setForm] = useState<ResultFormState>(EMPTY_RESULT_FORM);
  const formId = useId();

  const flags = useQuery({
    queryKey: ["reviewer", "result-flags", "high"],
    queryFn: () => api.resultFlags({ priority: "high", limit: 50 }),
    retry: (count, error) => !isAuthError(error) && count < 1,
  });
  const scan = useMutation({
    mutationFn: api.scanResults,
    onSuccess: () => {
      requestHaptic("success");
      void queryClient.invalidateQueries({ queryKey: ["reviewer", "result-flags"] });
      void queryClient.invalidateQueries({ queryKey: ["reviewer", "queue"] });
      void queryClient.invalidateQueries({ queryKey: ["reviewer", "shield"] });
    },
    onError: (error) => { if (isAuthError(error)) onAuthError(); },
  });
  const check = useMutation({
    mutationFn: (body: ResultCheckRequest) => api.checkResult(body),
    onSuccess: () => requestHaptic("success"),
    onError: (error) => { if (isAuthError(error)) onAuthError(); },
  });

  useEffect(() => {
    if (isAuthError(flags.error)) onAuthError();
  }, [flags.error, onAuthError]);

  const submitCheck = (event: FormEvent) => {
    event.preventDefault();
    if (!check.isPending) check.mutate(resultRequest(form));
  };

  return (
    <section aria-labelledby="results-heading" className="space-y-6 rounded-2xl border-2 border-border bg-card p-4 sm:p-5">
      <SectionHeading id="results-heading" icon={ScanSearch} title={t("resultChecksTitle")} intro={t("resultChecksIntro")} />

      <div role="note" className="flex items-start gap-3 rounded-xl border-2 border-info-border bg-info p-4 text-info-foreground">
        <AlertTriangle aria-hidden className="mt-0.5 size-6 shrink-0" />
        <p className="text-lg font-bold">{t("flagsCaution")}</p>
      </div>

      <div className="space-y-4">
        <Button variant="unstyled"
          type="button"
          disabled={scan.isPending}
          onClick={() => scan.mutate()}
          className="flex min-h-14 w-full items-center justify-center gap-2 rounded-xl bg-primary px-5 text-lg font-bold text-primary-foreground disabled:opacity-60 sm:w-auto"
        >
          {scan.isPending ? <Loader2 aria-hidden className="size-6 animate-spin" /> : <ScanSearch aria-hidden className="size-6" />}
          {scan.isPending ? t("scanning") : t("scanResults")}
        </Button>
        {scan.isError && <p role="alert" className="rounded-xl border-2 border-danger-border bg-danger p-4 font-semibold text-danger-foreground">{isAuthError(scan.error) ? t("reviewerKeyRejected") : t("scanFailed")}</p>}
        {scan.data && <ScanSummary data={scan.data} />}
      </div>

      <div className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-xl font-bold">{t("highPriorityFlags")}</h3>
          <Button variant="unstyled" type="button" onClick={() => void flags.refetch()} disabled={flags.isFetching} className="tap-target gap-2 rounded-xl border-2 border-input px-3 font-semibold">
            <RefreshCw aria-hidden className={`size-5 ${flags.isFetching ? "animate-spin" : ""}`} />{t("refresh")}
          </Button>
        </div>
        {flags.isPending && <LoadingSkeleton />}
        {flags.isError && <QueryError onRetry={() => void flags.refetch()} />}
        {flags.data && !flags.isError && (
          flags.data.items.length ? (
            <div tabIndex={0} role="region" aria-label={t("highPriorityFlags")} className="overflow-x-auto rounded-xl border-2 border-border">
              <table className="w-full min-w-[60rem] border-collapse text-left text-base">
                <caption className="sr-only">{t("highPriorityFlags")}</caption>
                <thead className="bg-muted">
                  <tr>
                    <th scope="col" className="p-3">{t("resultUnit")}</th>
                    <th scope="col" className="p-3">{t("resultRule")}</th>
                    <th scope="col" className="p-3">{t("resultPriority")}</th>
                    <th scope="col" className="p-3">{t("resultExplanation")}</th>
                  </tr>
                </thead>
                <tbody>
                  {flags.data.items.map((flag: ResultFlag & { pu_id?: string; id?: number }, index) => (
                    <tr key={flag.id ?? `${flag.pu_id}-${flag.rule}-${index}`} className="border-t-2 border-border align-top">
                      <td className="p-3 font-mono font-semibold">{flag.pu_id ?? "—"}</td>
                      <th scope="row" className="p-3 font-bold">{flag.rule}</th>
                      <td className="p-3">{flag.priority} ({priorityPercent(flag.score)}%)</td>
                      <td className="p-3">
                        <p>{flag.explanation}</p>
                        <BenignExplanations items={flag.benign_explanations} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : <p className="rounded-xl bg-muted p-4 text-muted-foreground">{t("noResultFlags")}</p>
        )}
        {flags.data?.note && <p className="rounded-xl bg-muted p-3">{flags.data.note}</p>}
      </div>

      <div className="space-y-4 border-t-2 border-border pt-6">
        <div>
          <h3 className="text-xl font-bold">{t("singleResultTitle")}</h3>
          <p className="mt-1 text-muted-foreground">{t("singleResultIntro")}</p>
        </div>
        <form onSubmit={submitCheck} className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            {RESULT_FIELDS.map(({ key, label }) => {
              const id = `${formId}-${key}`;
              return (
                <div key={key}>
                  <label htmlFor={id} className="mb-1 block font-semibold">{t(label)}</label>
                  <input
                    id={id}
                    type="number"
                    inputMode="numeric"
                    min={0}
                    step={1}
                    required
                    value={form[key]}
                    onChange={(event) => setForm((current) => ({ ...current, [key]: event.target.value }))}
                    className="min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-lg"
                  />
                </div>
              );
            })}
          </div>
          <Button variant="unstyled" type="submit" disabled={check.isPending} className="flex min-h-14 w-full items-center justify-center gap-2 rounded-xl bg-primary px-5 text-lg font-bold text-primary-foreground disabled:opacity-60 sm:w-auto">
            {check.isPending ? <Loader2 aria-hidden className="size-6 animate-spin" /> : <FileCheck2 aria-hidden className="size-6" />}
            {check.isPending ? t("checkingResult") : t("checkResult")}
          </Button>
          {check.isError && <p role="alert" className="rounded-xl border-2 border-danger-border bg-danger p-4 font-semibold text-danger-foreground">{isAuthError(check.error) ? t("reviewerKeyRejected") : t("resultCheckFailed")}</p>}
        </form>
        {check.data && <CheckedFlags result={check.data} />}
      </div>
    </section>
  );
}

function ScanSummary({ data }: { data: ResultScanResponse }) {
  const { t } = useAppSettings();
  const items = [
    { label: t("unitsFlagged"), value: metric(data.units_flagged) },
    { label: t("alertsPer1000"), value: metric(data.alerts_per_1000) },
    { label: t("watchlist"), value: metric(data.watchlist ?? data.watchlist_count) },
  ];
  return (
    <div aria-live="polite" className="rounded-xl border-2 border-primary bg-secondary p-4 text-secondary-foreground">
      <h3 className="text-lg font-bold">{t("scanComplete")}</h3>
      <dl className="mt-3 grid grid-cols-3 gap-2">
        {items.map((item) => (
          <div key={item.label} className="rounded-lg bg-background p-3 text-foreground">
            <dt className="text-sm font-semibold">{item.label}</dt>
            <dd className="mt-1 text-2xl font-bold">{item.value}</dd>
          </div>
        ))}
      </dl>
      {data.note && <p className="mt-3">{data.note}</p>}
    </div>
  );
}

function ShieldSection({ onAuthError }: { onAuthError: () => void }) {
  const { t } = useAppSettings();
  const shield = useQuery({
    queryKey: ["reviewer", "shield"],
    queryFn: api.verifyChain,
    retry: (count, error) => !isAuthError(error) && count < 1,
  });

  useEffect(() => {
    if (isAuthError(shield.error)) onAuthError();
  }, [shield.error, onAuthError]);

  return (
    <section aria-labelledby="shield-heading" className="space-y-4 rounded-2xl border-2 border-border bg-card p-4 sm:p-5">
      <SectionHeading id="shield-heading" icon={ShieldCheck} title={t("shieldTitle")} intro={t("shieldIntro")} />
      {shield.isPending && <LoadingSkeleton />}
      {shield.isError && <QueryError onRetry={() => void shield.refetch()} />}
      {shield.data && !shield.isError && (
        shield.data.valid ? (
          <div role="status" className="flex items-start gap-3 rounded-xl border-2 border-primary bg-secondary p-4 text-secondary-foreground">
            <ShieldCheck aria-hidden className="size-8 shrink-0" />
            <p className="text-xl font-bold">{t("chainIntact")}, {shield.data.entries_checked} {t("entries")}</p>
          </div>
        ) : (
          <div role="alert" className="flex items-start gap-3 rounded-xl border-2 border-danger-border bg-danger p-4 text-danger-foreground">
            <ShieldAlert aria-hidden className="size-8 shrink-0" />
            <div>
              <p className="text-xl font-bold">{t("tamperingDetected")} {shield.data.first_broken_id}</p>
              <p className="mt-1">{t("chainReason")}: {shield.data.reason}</p>
            </div>
          </div>
        )
      )}
      <Button variant="unstyled" type="button" onClick={() => void shield.refetch()} disabled={shield.isFetching} className="flex min-h-12 w-full items-center justify-center gap-2 rounded-xl border-2 border-primary px-5 font-bold text-primary disabled:opacity-60 sm:w-auto">
        <RefreshCw aria-hidden className={`size-5 ${shield.isFetching ? "animate-spin" : ""}`} />{t("refresh")}
      </Button>
    </section>
  );
}

type ReviewerTab = "queue" | "reports" | "results" | "shield";
const TABS: { id: ReviewerTab; label: MessageKey }[] = [
  { id: "queue", label: "queueTitle" },
  { id: "reports", label: "reportsTabTitle" },
  { id: "results", label: "resultChecksTitle" },
  { id: "shield", label: "shieldTitle" },
];

export function ReviewerScreen() {
  const { t } = useAppSettings();
  const [tab, setTab] = useState<ReviewerTab>("queue");
  const queryClient = useQueryClient();
  const [key, setKey] = useState("");
  const [unlocked, setUnlocked] = useState(false);
  const [authRejected, setAuthRejected] = useState(false);
  const keyId = useId();

  const clearReviewerQueries = useCallback(() => {
    void queryClient.removeQueries({ queryKey: ["reviewer"] });
  }, [queryClient]);

  useEffect(() => () => {
    setAdminKey(null);
  }, []);

  const onAuthError = useCallback(() => setAuthRejected(true), []);
  const changeKey = (value: string) => {
    setKey(value);
    setUnlocked(false);
    setAuthRejected(false);
    setAdminKey(null);
    clearReviewerQueries();
  };
  const unlock = (event: FormEvent) => {
    event.preventDefault();
    if (!key.trim()) return;
    setAdminKey(key);
    setAuthRejected(false);
    clearReviewerQueries();
    setUnlocked(true);
  };
  const clearKey = () => {
    setKey("");
    setUnlocked(false);
    setAuthRejected(false);
    setAdminKey(null);
    clearReviewerQueries();
  };

  return (
    <div className="space-y-6">
      <section aria-labelledby="page-title">
        <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("reviewerTitle")}</h1>
        <p className="mt-2 text-lg text-muted-foreground">{t("reviewerIntro")}</p>
      </section>

      <section aria-labelledby="reviewer-key-heading" className="rounded-2xl border-2 border-primary bg-card p-4 sm:p-5">
        <h2 id="reviewer-key-heading" className="flex items-center gap-2 text-xl font-bold"><KeyRound aria-hidden className="size-6 text-primary" />{t("reviewerAccess")}</h2>
        <form onSubmit={unlock} className="mt-4 space-y-3">
          <div>
            <label htmlFor={keyId} className="block text-lg font-semibold">{t("reviewerKey")}</label>
            <p id={`${keyId}-hint`} className="mt-1 text-muted-foreground">{t("reviewerKeyHint")}</p>
            <input
              id={keyId}
              type="password"
              required
              autoComplete="off"
              spellCheck={false}
              value={key}
              onChange={(event) => changeKey(event.target.value)}
              aria-describedby={`${keyId}-hint`}
              className="mt-2 min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-lg"
            />
          </div>
          <div className="flex flex-col gap-2 sm:flex-row">
            <Button variant="unstyled" type="submit" disabled={!key.trim()} className="flex min-h-14 items-center justify-center gap-2 rounded-xl bg-primary px-6 text-lg font-bold text-primary-foreground disabled:opacity-60">
              <KeyRound aria-hidden className="size-5" />{t("unlockReviewer")}
            </Button>
            {(key || unlocked) && <Button variant="unstyled" type="button" onClick={clearKey} className="min-h-12 rounded-xl border-2 border-input px-5 font-semibold">{t("clearReviewerKey")}</Button>}
          </div>
        </form>
        {authRejected && <p role="alert" className="mt-4 rounded-xl border-2 border-danger-border bg-danger p-4 text-lg font-bold text-danger-foreground">{t("reviewerKeyRejected")}</p>}
        {unlocked && !authRejected && <p role="status" className="mt-4 font-semibold text-primary">{t("reviewerUnlocked")}</p>}
      </section>

      {unlocked ? (
        <>
          <Tabs value={tab} onValueChange={(value) => { if (TABS.some((item) => item.id === value)) setTab(value as ReviewerTab); }}>
            <TabsList aria-label={t("reviewerSections")} className="grid h-auto grid-cols-2 gap-2 bg-transparent p-0 sm:grid-cols-4">
              {TABS.map((item) => <TabsTrigger key={item.id} value={item.id} className="min-h-14 rounded-xl border border-input px-2 font-bold data-[state=active]:bg-primary data-[state=active]:text-primary-foreground">{t(item.label)}</TabsTrigger>)}
            </TabsList>
            <TabsContent value="queue"><QueueSection onAuthError={onAuthError} /></TabsContent>
            <TabsContent value="reports"><ReportsSection onAuthError={onAuthError} /></TabsContent>
            <TabsContent value="results"><ResultSection onAuthError={onAuthError} /></TabsContent>
            <TabsContent value="shield"><ShieldSection onAuthError={onAuthError} /></TabsContent>
          </Tabs>
        </>
      ) : (
        <p className="rounded-2xl border-2 border-dashed border-input bg-muted p-5 text-lg text-muted-foreground">{t("reviewerLocked")}</p>
      )}
    </div>
  );
}
