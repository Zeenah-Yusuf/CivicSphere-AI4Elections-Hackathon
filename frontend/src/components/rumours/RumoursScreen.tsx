import { useId, useState, type FormEvent } from "react";
import { takeClaimText } from "@/lib/next-page";
import { useMutation } from "@tanstack/react-query";
import { CheckCircle2, ExternalLink, Loader2, MapPin, Send, ShieldAlert } from "lucide-react";
import { Button } from "@/components/ui/button";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { api } from "@/lib/api";
import type { ClaimChannel, ClaimResponse } from "@/lib/api-types";
import { useAppSettings } from "@/lib/app-settings";
import { LANGUAGES, type Lang, type MessageKey } from "@/lib/i18n";
import { requestHaptic } from "@/lib/haptics";
import { PhotoPicker } from "@/components/photo/PhotoPicker";
import { photoErrorKey } from "@/lib/photo";
import type { PhotoMessageKey } from "@/lib/ui-messages";

const CHANNELS: ClaimChannel[] = ["whatsapp", "facebook", "x_post", "sms", "other"];
const MAX = 500;

function ClaimResult({ res, onReset, photoMessage }: { res: ClaimResponse; onReset: () => void; photoMessage: PhotoMessageKey | null }) {
  const { t } = useAppSettings();
  const pct = Math.round(Math.min(1, Math.max(0, res.priority)) * 100);
  return (
    <section aria-labelledby="claim-result" aria-live="polite" className="space-y-4 rounded-2xl border-2 border-primary bg-card p-5">
      <h2 id="claim-result" className="flex items-center gap-2 text-2xl font-bold"><CheckCircle2 aria-hidden className="size-7 text-primary" />{t("rumourSent")}</h2>
      <p className="text-lg font-semibold">{t("factCheckerWillReview")}</p>
      {photoMessage && <p role="status" className={photoMessage === "photoAdded" ? "font-semibold text-primary" : "font-semibold text-destructive"}>{t(photoMessage)}</p>}

      <div>
        <p id="prio-label" className="mb-1 font-semibold">{t("reviewPriority")}: {pct}%</p>
        <div role="meter" aria-labelledby="prio-label" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct} className="h-4 overflow-hidden rounded-full border-2 border-border bg-muted">
          <div className="h-full bg-accent" style={{ width: `${pct}%` }} />
        </div>
      </div>

      <div>
        <h3 className="mb-2 text-lg font-bold">{t("similarClaims")}</h3>
        {res.similar_claims.length ? (
          <ul className="space-y-2">
            {res.similar_claims.map((c) => (
              <li key={c.claim_id} className="grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto] rounded-xl border-2 border-border p-3">
                <p className="min-w-0">{t("claimNumber")} #{c.claim_id} — {c.label ? `${t("reviewedAs")} "${c.label}"` : t("notYetReviewed")}</p>
                <p className="shrink-0 font-semibold">{Math.round(c.similarity * 100)}% {t("similar")}</p>
              </li>
            ))}
          </ul>
        ) : <p className="text-muted-foreground">{t("noSimilarClaims")}</p>}
      </div>

      {res.suggested_label && (
        <p className="text-sm text-muted-foreground">{t("looksSimilarTo")}: {res.suggested_label}</p>
      )}
      {res.note && <p className="rounded-xl bg-muted p-3">{res.note}</p>}

      <Button variant="unstyled" type="button" onClick={onReset} className="flex min-h-12 w-full items-center justify-center rounded-xl border-2 border-primary px-4 font-bold text-primary sm:w-auto">{t("checkAnother")}</Button>
    </section>
  );
}

export function RumoursScreen() {
  const { t, lang, selectedUnitId } = useAppSettings();
  const ids = { text: useId(), lang: useId(), ch: useId(), media: useId(), spread: useId(), unit: useId() };
  const [text, setText] = useState(() => takeClaimText() ?? "");
  const [language, setLanguage] = useState<Lang | "">("");
  const [channel, setChannel] = useState<ClaimChannel>("whatsapp");
  const [media, setMedia] = useState(false);
  const [photos, setPhotos] = useState<Blob[]>([]);
  const [photoMessage, setPhotoMessage] = useState<PhotoMessageKey | null>(null);
  const [spread, setSpread] = useState(20);
  const [useUnit, setUseUnit] = useState(true);
  const msgLang = language || lang;

  const claim = useMutation({
    mutationFn: async () => {
      const res = await api.claim({
        text: text.trim(), language: msgLang, channel, media_attached: media || photos.length > 0, spread_estimate: spread,
        ...(useUnit && selectedUnitId ? { pu_id: selectedUnitId } : {}),
      });
      // upload_token stays in this closure only (memory), never stored.
      const token = res.upload_token;
      let message: PhotoMessageKey | null = null;
      if (token) {
        for (const p of photos) {
          try { await api.claimPhoto(res.review_item_id, token, p); message ??= "photoAdded"; }
          catch (error) { message = photoErrorKey(error) ?? "photoFailed"; }
        }
      }
      setPhotoMessage(message);
      setPhotos([]);
      return res;
    },
    onSuccess: () => requestHaptic("success"),
  });

  const onSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (text.trim() && !claim.isPending) claim.mutate();
  };
  const reset = () => { setPhotoMessage(null); setPhotos([]); claim.reset(); setText(""); setMedia(false); setSpread(20); };

  return (
    <section aria-labelledby="page-title" className="space-y-6">
      <div>
        <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("rumoursTitle")}</h1>
        <p className="mt-2 text-lg text-muted-foreground">{t("rumoursIntro")}</p>
      </div>

      <div role="note" className="flex items-start gap-3 rounded-xl border-2 border-danger-border bg-danger p-4 text-danger-foreground">
        <ShieldAlert aria-hidden className="mt-0.5 size-6 shrink-0" />
        <div className="space-y-1">
          <p className="text-lg font-bold">{t("rumourGuidance")}</p>
          <a href="https://cvr.inecnigeria.org" target="_blank" rel="noopener noreferrer" className="inline-flex min-h-12 items-center gap-2 font-semibold underline">
            {t("openInec")} <ExternalLink aria-hidden className="size-4" />
          </a>
        </div>
      </div>

      {claim.data ? <ClaimResult res={claim.data} onReset={reset} photoMessage={photoMessage} /> : (
        <form onSubmit={onSubmit} className="space-y-5">
          <div className="space-y-1">
            <label htmlFor={ids.text} className="block text-lg font-semibold">{t("rumourText")}</label>
            <p id={`${ids.text}-hint`} className="text-muted-foreground">{t("rumourTextHint")}</p>
            <textarea id={ids.text} required rows={4} maxLength={MAX} value={text} onChange={(e) => setText(e.target.value)}
              aria-describedby={`${ids.text}-hint ${ids.text}-count`} className="block w-full rounded-xl border-2 border-input bg-background p-4 text-lg" />
            <p id={`${ids.text}-count`} className="text-right text-sm text-muted-foreground">{MAX - text.length} {t("charsLeft")}</p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1">
              <label htmlFor={ids.lang} className="block text-lg font-semibold">{t("rumourLanguage")}</label>
              <select id={ids.lang} value={msgLang} onChange={(e) => setLanguage(e.target.value as Lang)} className="block min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-lg">
                {LANGUAGES.map((l) => <option key={l.code} value={l.code}>{l.native}</option>)}
              </select>
            </div>
            <div className="space-y-1">
              <label htmlFor={ids.ch} className="block text-lg font-semibold">{t("channelLabel")}</label>
              <select id={ids.ch} value={channel} onChange={(e) => setChannel(e.target.value as ClaimChannel)} className="block min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-lg">
                {CHANNELS.map((c) => <option key={c} value={c}>{t(`ch_${c}` as MessageKey)}</option>)}
              </select>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <input id={ids.media} type="checkbox" checked={media} onChange={(e) => setMedia(e.target.checked)} className="size-7 shrink-0 accent-primary" />
            <label htmlFor={ids.media} className="text-lg font-semibold">{t("mediaAttached")}</label>
          </div>
          <PhotoPicker photos={photos} onChange={setPhotos} />

          <div className="space-y-2">
            <label htmlFor={ids.spread} className="block text-lg font-semibold">{t("spreadLabel")} <span className="text-primary">{spread}</span></label>
            <input id={ids.spread} type="range" min={0} max={100} step={5} value={spread} onChange={(e) => setSpread(Number(e.target.value))}
              aria-valuetext={`${spread} / 100`} className="h-12 w-full accent-primary" />
            <div className="flex justify-between text-sm text-muted-foreground" aria-hidden><span>{t("spreadLow")}</span><span>{t("spreadHigh")}</span></div>
          </div>

          <div className="rounded-xl border-2 border-border p-4">
            <p className="flex items-center gap-2 font-semibold"><MapPin aria-hidden className="size-5" />{t("unitOptional")}</p>
            {selectedUnitId ? (
              <div className="mt-2 flex items-center gap-3">
                <input id={ids.unit} type="checkbox" checked={useUnit} onChange={(e) => setUseUnit(e.target.checked)} className="size-7 shrink-0 accent-primary" />
                <label htmlFor={ids.unit} className="text-lg font-bold">{selectedUnitId}</label>
              </div>
            ) : <p className="mt-1 text-muted-foreground">{t("noUnitSelected")}</p>}
          </div>

          <Button variant="unstyled" type="submit" disabled={!text.trim() || claim.isPending}
            className="flex min-h-14 w-full items-center justify-center gap-2 rounded-xl bg-primary px-6 text-lg font-bold text-primary-foreground disabled:opacity-60 sm:w-auto">
            {claim.isPending ? <Loader2 aria-hidden className="size-6 animate-spin" /> : <Send aria-hidden className="size-6" />}{t("submitRumour")}
          </Button>
          {claim.isPending && <LoadingSkeleton />}
          {claim.isError && <div role="alert" className="space-y-3 rounded-xl border-2 border-danger-border bg-danger p-4 text-danger-foreground"><p className="font-semibold">{t("claimFailed")}</p><Button variant="outline" onClick={() => claim.mutate()}>{t("retry")}</Button></div>}
        </form>
      )}
    </section>
  );
}
