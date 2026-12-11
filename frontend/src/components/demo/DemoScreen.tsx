import { useEffect, useId, useState, type ReactNode } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, KeyRound, MapPin, RefreshCw, Send } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { AdvisoryList } from "@/components/ask/AdvisoryList";
import { ReceiptRow } from "@/components/report/ReceiptRow";
import { PriorityBar } from "@/components/reviewer/ReviewerScreen";
import { ApiError, api, setAdminKey } from "@/lib/api";
import { useAppSettings } from "@/lib/app-settings";
import { DEMO_UNIT_ID, findDemoReport, handleDemoReport, resolveDemoClaim } from "@/lib/demo-flow";
import { enqueueReport, syncNow } from "@/lib/report-queue";
import { requestHaptic } from "@/lib/haptics";
import { useReportQueue } from "@/hooks/use-report-queue";
import { useOnline } from "@/hooks/use-online";

function Band({ title, children }: { title: string; children: ReactNode }) {
  return <section className="space-y-4 border-t border-border pt-6"><h2 className="text-2xl font-bold">{title}</h2>{children}</section>;
}

export function DemoScreen() {
  const { t, lang, setSelectedUnitId } = useAppSettings();
  const online = useOnline();
  const qc = useQueryClient();
  const ids = { rumour: useId(), report: useId(), key: useId(), note: useId() };
  const [picked, setPicked] = useState(false);
  const [rumourText, setRumourText] = useState<string>(t("demoRumourText"));
  const [reportText, setReportText] = useState<string>(t("demoReportText"));
  const [reviewerKey, setReviewerKey] = useState("");
  const [unlocked, setUnlocked] = useState(false);
  const [note, setNote] = useState("");
  const [operationId, setOperationId] = useState<string | null>(null);
  const [claimResolved, setClaimResolved] = useState(false);
  const [readbackFailed, setReadbackFailed] = useState(false);
  const { receipts, ops, syncing } = useReportQueue();
  const receipt = receipts.find((r) => r.operation_id === operationId);
  const rejected = ops.find((op) => op.operation_id === operationId && op.state === "rejected");

  useEffect(() => () => {
    setAdminKey(null);
    qc.removeQueries({ queryKey: ["demo", "queue"] });
  }, [qc]);

  const spine = useQuery({ queryKey: ["demo", "spine"], queryFn: () => api.unitSpine(DEMO_UNIT_ID), enabled: picked, retry: false });
  const queue = useQuery({ queryKey: ["demo", "queue"], queryFn: () => api.queue({ status: "open", limit: 200 }), enabled: unlocked, retry: false });
  const reportItem = findDemoReport(queue.data?.items ?? [], receipt?.receipt);
  const keyError = queue.error instanceof ApiError && queue.error.status === 401;

  async function readBack() {
    const results = await Promise.all([
      spine.refetch(),
      ...(unlocked ? [queue.refetch()] : []),
    ]);
    const failed = results.some((result) => result.isError);
    setReadbackFailed(failed);
    await qc.invalidateQueries({ queryKey: ["receipt"] });
    await qc.invalidateQueries({ queryKey: ["spine"] });
    await qc.invalidateQueries({ queryKey: ["reviewer"] });
  }

  const claim = useMutation({
    mutationFn: () => api.claim({ text: rumourText.trim(), language: lang, pu_id: DEMO_UNIT_ID, channel: "whatsapp", media_attached: false, spread_estimate: 40 }),
    onSuccess: async () => { requestHaptic("success"); await readBack(); },
  });
  const report = useMutation({
    mutationFn: () => enqueueReport({ pu_id: DEMO_UNIT_ID, category: "queue_management", description: reportText.trim(), has_photo_evidence: false }),
    onSuccess: async (op) => { setOperationId(op.operation_id); requestHaptic("success"); await syncNow(); await readBack(); },
    onError: () => requestHaptic("error"),
  });
  const resolveClaim = useMutation({
    mutationFn: async () => {
      if (!claim.data) throw new Error("No demo claim");
      await resolveDemoClaim(claim.data.review_item_id, t("demoClaimNote"));
    },
    onSuccess: async () => { setClaimResolved(true); requestHaptic("success"); await readBack(); },
  });
  const handleReport = useMutation({
    mutationFn: async () => {
      if (!reportItem || !receipt) throw new Error("No demo report");
      await handleDemoReport(reportItem, receipt.receipt, note);
    },
    onSuccess: async () => { requestHaptic("success"); await readBack(); },
  });
  const busy = claim.isPending || report.isPending || resolveClaim.isPending || handleReport.isPending;

  const failure = (error: unknown, retry: () => void) => error ? <div role="alert" className="space-y-2 rounded-xl border border-danger-border bg-danger p-4 text-danger-foreground">
    <p>{error instanceof ApiError && error.status === 401 ? t("reviewerKeyNotAccepted") : t("loadFailed")}</p>
    <Button variant="outline" disabled={!online || busy} onClick={retry}><RefreshCw aria-hidden />{t("retry")}</Button>
  </div> : null;

  return <div className="space-y-6">
    <h1 className="text-3xl font-bold">{t("demoTitle")}</h1>
    <p role="note" className="rounded-xl border border-warning-border bg-warning p-4 text-warning-foreground">{t("demoNotice")}</p>
    {!online && <p role="status">{t("demoLiveOnly")}</p>}

    <Band title={t("demoUnit")}>
      <Button disabled={!online || busy || picked} onClick={() => { setPicked(true); setSelectedUnitId(DEMO_UNIT_ID); }}><MapPin aria-hidden />{t("demoPickUnit")}</Button>
      {picked && <>
        {spine.isPending && <LoadingSkeleton />}
        {failure(spine.error, () => void spine.refetch())}
        {spine.data && <><p className="text-xl font-bold">{spine.data.unit.pu_id} · {spine.data.unit.state}</p><p className="font-semibold text-muted-foreground">{t("simulatedData")}</p><h3 className="text-xl font-bold">{t("advisories")}</h3>{spine.data.advisories.length ? <AdvisoryList advisories={spine.data.advisories} /> : <p>{t("noAdvisories")}</p>}</>}
      </>}
    </Band>

    <Band title={t("demoRumour")}>
      <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); if (!busy && !claim.data && online && spine.data) claim.mutate(); }}>
        <label htmlFor={ids.rumour} className="font-semibold">{t("rumourText")}</label>
        <Textarea id={ids.rumour} rows={4} maxLength={500} value={rumourText} disabled={!!claim.data || busy} onChange={(e) => setRumourText(e.target.value)} />
        <Button type="submit" disabled={!online || !spine.data || busy || !!claim.data || !rumourText.trim()}><Send aria-hidden />{t("submitRumour")}</Button>
      </form>
      {claim.isPending && <LoadingSkeleton />}
      {failure(claim.error, () => claim.mutate())}
      {claim.data && <div role="status" className="space-y-3"><p className="flex items-center gap-2 font-bold text-primary"><CheckCircle2 aria-hidden />{t("rumourSent")}</p><p>{t("factCheckerWillReview")}</p><p>{claim.data.note}</p><PriorityBar value={claim.data.priority} /></div>}
    </Band>

    <Band title={t("demoReport")}>
      <p>{t("noIdentity")}</p><p>{t("reportPrivacy")}</p>
      <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); if (!busy && !operationId && claim.data) report.mutate(); }}>
        <label htmlFor={ids.report} className="font-semibold">{t("descriptionLabel")}</label>
        <Textarea id={ids.report} rows={4} maxLength={1000} value={reportText} disabled={!!operationId || busy} onChange={(e) => setReportText(e.target.value)} />
        <Button type="submit" disabled={!claim.data || busy || !!operationId || !reportText.trim()}><Send aria-hidden />{t("submitReport")}</Button>
      </form>
      {report.isPending && <LoadingSkeleton />}
      {failure(report.error, () => report.mutate())}
      {operationId && !receipt && <div role="status" className="space-y-3"><p>{rejected ? t("demoReportRejected") : t("demoWaiting")}</p><Button variant="outline" disabled={!online || syncing || !!rejected} onClick={() => void syncNow().then(readBack)}>{t("demoRetrySync")}</Button></div>}
      {receipt && <p role="status" className="font-bold">{t("reportReceipt")}: {receipt.receipt}</p>}
    </Band>

    <Band title={t("demoReview")}>
      <p>{t("demoReviewHint")}</p>
      <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); if (!reviewerKey.trim()) return; setAdminKey(reviewerKey); qc.removeQueries({ queryKey: ["demo", "queue"] }); setUnlocked(true); }}>
        <label htmlFor={ids.key} className="font-semibold">{t("reviewerKey")}</label>
        <p id={`${ids.key}-hint`}>{t("reviewerKeyHint")}</p>
        <Input id={ids.key} type="password" autoComplete="off" spellCheck={false} aria-describedby={`${ids.key}-hint`} value={reviewerKey} onChange={(e) => { setReviewerKey(e.target.value); setAdminKey(null); setUnlocked(false); qc.removeQueries({ queryKey: ["demo", "queue"] }); }} />
        <div className="flex flex-wrap gap-3"><Button type="submit" disabled={!online || busy || !reviewerKey.trim()}><KeyRound aria-hidden />{t("unlockReviewer")}</Button><Button variant="outline" onClick={() => { setReviewerKey(""); setAdminKey(null); setUnlocked(false); qc.removeQueries({ queryKey: ["demo", "queue"] }); }}>{t("clearReviewerKey")}</Button></div>
      </form>
      {!unlocked && <p>{t("demoQueueLocked")}</p>}
      {unlocked && <>
        <Button variant="outline" disabled={!online || queue.isFetching || busy} onClick={() => void queue.refetch()}><RefreshCw aria-hidden />{t("refresh")}</Button>
        {queue.isPending && <LoadingSkeleton />}
        {failure(queue.error, () => void queue.refetch())}
        {queue.data && !queue.isError && (queue.data.items.length ? <ul className="space-y-3">{queue.data.items.map((item) => <li key={item.id} className="space-y-2 rounded-xl border border-border bg-card p-4"><h3 className="text-lg font-bold">#{item.id} · {t(item.module === "claim" ? "moduleClaim" : item.module === "observe" ? "moduleObserve" : "moduleResult")}</h3><p>{item.pu_id} · {t("simulatedData")}</p><p>{item.summary}</p>{item.receipt && <p>{t("reportReceipt")}: {item.receipt}</p>}<PriorityBar value={item.priority} /></li>)}</ul> : <p>{t("queueEmpty")}</p>)}
        <Button disabled={!online || busy || keyError || !claim.data || claimResolved || queue.isError || !queue.data?.items.some((item) => item.id === claim.data?.review_item_id && item.module === "claim")} onClick={() => resolveClaim.mutate()}><CheckCircle2 aria-hidden />{t("demoResolveClaim")}</Button>
        {failure(resolveClaim.error, () => resolveClaim.mutate())}
        {claimResolved && <p role="status" className="font-semibold text-primary">{t("demoClaimResolved")}</p>}
        <div className="space-y-2"><label htmlFor={ids.note} className="font-semibold">{t("reportNoteLabel")}</label><p id={`${ids.note}-warning`} className="rounded-xl bg-warning p-3 text-warning-foreground">{t("reportNoteWarning")}</p><Textarea id={ids.note} maxLength={500} rows={3} value={note} aria-describedby={`${ids.note}-warning`} onChange={(e) => setNote(e.target.value)} /><p>{t("reportNoteRequired")}</p></div>
        <Button disabled={!online || busy || !claimResolved || keyError || queue.isError || !reportItem || !note.trim()} onClick={() => handleReport.mutate()}><CheckCircle2 aria-hidden />{t("markHandled")}</Button>
        {receipt && !reportItem && !handleReport.isSuccess && <p role="status">{t("demoNoReportItem")}</p>}
        {failure(handleReport.error, () => handleReport.mutate())}
      </>}
    </Band>

    <Band title={t("demoOutcome")}>
      <Button variant="outline" disabled={!picked || !online || busy || spine.isFetching} onClick={() => void readBack()}><RefreshCw aria-hidden />{t("demoRefresh")}</Button>
      {readbackFailed && <p role="alert">{t("demoNotRefreshed")}</p>}
      {spine.data && !spine.isError && <div aria-live="polite" className="space-y-3"><h3 className="text-xl font-bold">{t("advisories")}</h3>{spine.data.advisories.length ? <AdvisoryList advisories={spine.data.advisories} /> : <p>{t("noAdvisories")}</p>}{claimResolved && <p className="font-semibold">{t(spine.data.advisories.some((advisory) => advisory.kind === "verification") ? "demoAdvisoryRemains" : "demoAdvisoryCleared")}</p>}</div>}
      {receipt && <ul><ReceiptRow r={receipt} /></ul>}
    </Band>
  </div>;
}