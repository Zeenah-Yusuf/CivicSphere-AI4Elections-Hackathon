import { useEffect, useId, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Accessibility, CheckCircle2, CloudRain, Database, ExternalLink, Signal, XCircle, Zap } from "lucide-react";
import { api } from "@/lib/api";
import { loadHelpChoice } from "@/lib/help-match";
import type { PollingUnit } from "@/lib/api-types";
import { useAppSettings } from "@/lib/app-settings";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { Button } from "@/components/ui/button";
import { AdvisoryList } from "@/components/ask/AdvisoryList";

function Dropdown({ label, value, options, disabled, loading, error, onRetry, onChange }: {
  label: string; value: string; options: string[] | undefined; disabled?: boolean; loading?: boolean; error?: boolean;
  onRetry: () => void; onChange: (v: string) => void;
}) {
  const { t } = useAppSettings();
  const id = useId();
  return (
    <div className="space-y-1">
      <label htmlFor={id} className="block text-lg font-semibold">{label}</label>
      <select
        id={id}
        value={value}
        disabled={disabled || loading || !options}
        onChange={(e) => onChange(e.target.value)}
        aria-busy={loading}
        className="block min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-lg disabled:opacity-60"
      >
        <option value="">{loading ? t("loading") : t("choose")}</option>
        {options?.map((o) => <option key={o} value={o}>{o}</option>)}
      </select>
      {loading && <LoadingSkeleton rows={1} />}
      {!loading && options?.length === 0 && <p role="status">{t("noUnits")}</p>}
      {error && (
        <p role="alert" className="flex flex-wrap items-center gap-2 text-danger-foreground">
          {t("loadFailed")}
          <Button variant="unstyled" type="button" onClick={onRetry} className="tap-target rounded-lg px-2 font-semibold underline">{t("retry")}</Button>
        </p>
      )}
    </div>
  );
}

function Badge({ ok, icon: Icon, label, value }: { ok: boolean | null; icon: typeof Zap; label: string; value: string }) {
  const cls = ok === null ? "border-border bg-muted text-foreground" : ok ? "border-primary bg-secondary text-secondary-foreground" : "border-warning-border bg-warning text-warning-foreground";
  return (
    <li className={`inline-flex items-center gap-1.5 rounded-full border-2 px-3 py-1 text-sm font-semibold ${cls}`}>
      <Icon aria-hidden className="size-4" />
      <span>{label}: {value}</span>
    </li>
  );
}

const goodLevel = (v: string) => {
  const s = v.toLowerCase();
  if (["good", "high", "strong", "low_risk"].includes(s)) return true;
  if (["none", "poor", "weak", "no"].includes(s)) return false;
  return null;
};
const riskOk = (v: string) => {
  const s = v.toLowerCase();
  if (s === "low" || s === "none") return true;
  if (s === "high") return false;
  return null;
};

function UnitCard({ unit, active, onSelect }: { unit: PollingUnit; active: boolean; onSelect: () => void }) {
  const { t } = useAppSettings();
  const yn = (b: boolean) => (b ? t("yes") : t("no"));
  return (
    <li className={`space-y-3 rounded-2xl border-2 p-4 ${active ? "border-primary bg-secondary/50" : "border-border bg-card"}`}>
      <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2">
        <div className="min-w-0">
          <h3 className="text-xl font-bold">{unit.pu_id}</h3>
          <p className="text-lg">{unit.settlement}</p>
          <p className="text-sm font-semibold text-muted-foreground">{t("simulatedData")}</p>
        </div>
        {active && (
          <span className="inline-flex shrink-0 items-center gap-1 rounded-full bg-primary px-3 py-1 text-sm font-bold text-primary-foreground">
            <CheckCircle2 aria-hidden className="size-4" />{t("activeUnit")}
          </span>
        )}
      </div>
      <dl className="grid grid-cols-2 gap-2 text-base">
        <div><dt className="text-sm text-muted-foreground">{t("registeredVoters")}</dt><dd className="font-semibold">{unit.registered_voters.toLocaleString()}</dd></div>
        <div><dt className="text-sm text-muted-foreground">{t("distanceHq")}</dt><dd className="font-semibold">{unit.distance_to_lga_hq_km} {t("km")}</dd></div>
      </dl>
      <ul className="flex flex-wrap gap-2">
        <Badge ok={unit.accessible_venue} icon={unit.accessible_venue ? Accessibility : XCircle} label={t("accessibleVenue")} value={yn(unit.accessible_venue)} />
        <Badge ok={unit.has_grid_power} icon={Zap} label={t("gridPower")} value={yn(unit.has_grid_power)} />
        <Badge ok={goodLevel(String(unit.network_coverage))} icon={Signal} label={t("network")} value={String(unit.network_coverage)} />
        <Badge ok={riskOk(String(unit.climate_risk))} icon={CloudRain} label={t("climateRisk")} value={String(unit.climate_risk)} />
      </ul>
      <Button variant="unstyled"
        type="button"
        onClick={onSelect}
        aria-label={`${active ? t("unitDetails") : t("selectUnit")} ${unit.pu_id}`}
        aria-pressed={active}
        className="flex min-h-12 w-full items-center justify-center rounded-xl bg-primary px-4 font-bold text-primary-foreground aria-pressed:bg-secondary aria-pressed:text-secondary-foreground sm:w-auto"
      >
        {active ? t("unitDetails") : t("selectUnit")}
      </Button>
    </li>
  );
}

function SpinePanel({ puId }: { puId: string }) {
  const { t, setSelectedUnitId } = useAppSettings();
  const ref = useRef<HTMLHeadingElement>(null);
  const q = useQuery({ queryKey: ["spine", puId], queryFn: () => api.unitSpine(puId) });
  useEffect(() => ref.current?.focus(), [puId]);
  return (
    <section aria-labelledby="spine-title" className="space-y-4 rounded-2xl border-2 border-primary bg-card p-5">
      <div className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2">
        <h2 id="spine-title" ref={ref} tabIndex={-1} className="min-w-0 text-2xl font-bold outline-hidden">{t("unitDetails")}: {puId}</h2>
        <Button variant="unstyled" type="button" onClick={() => setSelectedUnitId(null)} className="tap-target rounded-lg px-3 text-sm font-semibold underline">{t("clearUnit")}</Button>
      </div>
      {q.isPending && <LoadingSkeleton />}
      {q.isError && (
        <p role="alert">{t("loadFailed")} <Button variant="unstyled" type="button" onClick={() => void q.refetch()} className="tap-target rounded-lg px-2 font-semibold underline">{t("retry")}</Button></p>
      )}
      {q.data && (
        <>
          <div>
            <h3 className="mb-2 text-lg font-bold">{t("advisories")}</h3>
            {q.data.advisories.length ? <AdvisoryList advisories={q.data.advisories} /> : <p className="text-muted-foreground">{t("noAdvisories")}</p>}
          </div>
          <div>
            <h3 className="mb-2 text-lg font-bold">{t("openItems")}</h3>
            {q.data.open_items.length ? (
              <ul className="space-y-2">
                {q.data.open_items.map((it) => (
                  <li key={it.id} className="rounded-xl border-2 border-border p-3">
                    <p className="text-sm text-muted-foreground">
                      {t("module")}: <strong className="text-foreground">{it.module}</strong> · {t("priority")}: <strong className="text-foreground">{typeof it.priority === "number" ? it.priority.toFixed(2) : String(it.priority)}</strong>
                    </p>
                    <p className="mt-1">{it.summary}</p>
                  </li>
                ))}
              </ul>
            ) : <p className="text-muted-foreground">{t("noOpenItems")}</p>}
          </div>
        </>
      )}
    </section>
  );
}

export function UnitScreen() {
  const { t, selectedUnitId, setSelectedUnitId } = useAppSettings();
  const [state, setState] = useState("");
  const [lga, setLga] = useState("");
  const [ward, setWard] = useState("");

  const states = useQuery({ queryKey: ["geo", "states"], queryFn: api.states, staleTime: Infinity });
  const lgas = useQuery({ queryKey: ["geo", "lgas", state], queryFn: () => api.lgas(state), enabled: !!state, staleTime: Infinity });
  const wards = useQuery({ queryKey: ["geo", "wards", lga], queryFn: () => api.wards(lga), enabled: !!lga, staleTime: Infinity });
  useEffect(() => {
    const help = loadHelpChoice();
    if (help?.state) { setState(help.state); setLga(help.lga); }
  }, []);
  const units = useQuery({ queryKey: ["units", ward], queryFn: () => api.units(ward), enabled: !!ward });

  return (
    <section aria-labelledby="page-title" className="space-y-6">
      <div>
        <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("unitTitle")}</h1>
        <p className="mt-2 text-lg text-muted-foreground">{t("unitIntro")}</p>
      </div>

      <div role="note" className="flex items-start gap-3 rounded-xl border-2 border-warning-border bg-warning p-4 text-warning-foreground">
        <Database aria-hidden className="mt-0.5 size-6 shrink-0" />
        <div className="min-w-0 space-y-2">
          <p className="text-lg font-bold">{t("simulatedBanner")}</p>
          <a href="https://cvr.inecnigeria.org/pu" target="_blank" rel="noopener noreferrer" className="inline-flex min-h-12 items-center gap-2 font-semibold underline">
            {t("findRealUnit")} <ExternalLink aria-hidden className="size-4" />
          </a>
        </div>
      </div>

      {selectedUnitId && <SpinePanel puId={selectedUnitId} />}

      <div className="space-y-4">
        <Dropdown label={t("stateLabel")} value={state} options={states.data?.items} loading={states.isPending} error={states.isError} onRetry={() => void states.refetch()}
          onChange={(v) => { setState(v); setLga(""); setWard(""); }} />
        <Dropdown label={t("lgaLabel")} value={lga} options={lgas.data?.items} disabled={!state} loading={!!state && lgas.isPending} error={lgas.isError} onRetry={() => void lgas.refetch()}
          onChange={(v) => { setLga(v); setWard(""); }} />
        <Dropdown label={t("wardLabel")} value={ward} options={wards.data?.items} disabled={!lga} loading={!!lga && wards.isPending} error={wards.isError} onRetry={() => void wards.refetch()}
          onChange={setWard} />
      </div>

      {ward && (
        <div aria-live="polite" className="space-y-3">
          <h2 className="text-2xl font-bold">{t("unitsHeading")} <span className="text-base font-semibold text-muted-foreground">· {t("simulatedData")}</span></h2>
          {units.isPending && <LoadingSkeleton />}
          {units.isError && <p role="alert">{t("loadFailed")} <Button variant="unstyled" type="button" onClick={() => void units.refetch()} className="tap-target rounded-lg px-2 font-semibold underline">{t("retry")}</Button></p>}
          {units.data && (units.data.items.length ? (
            <ul className="space-y-3">
              {units.data.items.map((u) => (
                <UnitCard key={u.pu_id} unit={u} active={u.pu_id === selectedUnitId}
                  onSelect={() => { setSelectedUnitId(u.pu_id); window.scrollTo({ top: 0, behavior: "smooth" }); }} />
              ))}
            </ul>
          ) : <p className="text-muted-foreground">{t("noUnits")}</p>)}
        </div>
      )}
    </section>
  );
}
