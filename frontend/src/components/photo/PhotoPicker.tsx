import { useEffect, useId, useMemo, useRef, useState } from "react";
import { Camera, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAppSettings } from "@/lib/app-settings";
import { MAX_PHOTOS, resizePhoto } from "@/lib/photo";

/** Up to three resized photos; parent owns the list of JPEG Blobs. */
export function PhotoPicker({ photos, onChange }: { photos: Blob[]; onChange: (photos: Blob[]) => void }) {
  const { t } = useAppSettings();
  const id = useId();
  const input = useRef<HTMLInputElement>(null);
  const [failed, setFailed] = useState(false);
  const urls = useMemo(() => photos.map((p) => URL.createObjectURL(p)), [photos]);
  useEffect(() => () => urls.forEach((u) => URL.revokeObjectURL(u)), [urls]);

  const add = async (files: FileList | null) => {
    setFailed(false);
    const room = MAX_PHOTOS - photos.length;
    const picked = Array.from(files ?? []).slice(0, room);
    const out: Blob[] = [];
    for (const f of picked) {
      try { out.push(await resizePhoto(f)); } catch { setFailed(true); }
    }
    if (out.length) onChange([...photos, ...out]);
    if (input.current) input.current.value = "";
  };

  return (
    <div className="space-y-3">
      <p id={`${id}-hint`} className="font-semibold">{t("photoHint")}</p>
      <p className="text-sm text-muted-foreground">{t("photoDemoNote")}</p>
      <input ref={input} id={id} type="file" accept="image/*" multiple className="sr-only" tabIndex={-1}
        aria-describedby={`${id}-hint ${id}-limit`} onChange={(e) => void add(e.target.files)} />
      <Button variant="unstyled" type="button" disabled={photos.length >= MAX_PHOTOS} onClick={() => input.current?.click()}
        aria-describedby={`${id}-hint ${id}-limit`}
        className="flex min-h-14 w-full items-center justify-center gap-2 rounded-xl border-2 border-primary px-4 text-lg font-bold text-primary disabled:opacity-60 sm:w-auto">
        <Camera aria-hidden className="size-6 shrink-0" />{t("photoAdd")}
      </Button>
      <p id={`${id}-limit`} className="text-sm text-muted-foreground">{t("photoLimit")}</p>
      {failed && <p role="alert" className="font-semibold text-destructive">{t("photoFailed")}</p>}
      {photos.length > 0 && (
        <ul className="flex flex-wrap gap-3">
          {urls.map((u, i) => (
            <li key={u} className="space-y-2">
              <img src={u} alt={t("photoAlt")} className="size-28 rounded-xl border border-border object-cover" />
              <Button variant="unstyled" type="button" onClick={() => onChange(photos.filter((_, j) => j !== i))}
                className="flex min-h-14 w-28 items-center justify-center gap-1 rounded-xl border-2 border-border px-2 text-sm font-bold">
                <X aria-hidden className="size-5 shrink-0" />{t("photoRemove")}
              </Button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
