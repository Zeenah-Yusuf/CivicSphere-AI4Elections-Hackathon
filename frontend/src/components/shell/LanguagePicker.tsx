import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogTitle, DialogDescription } from "@/components/ui/dialog";
import { Check } from "lucide-react";
import { LANGUAGES } from "@/lib/i18n";
import { useAppSettings } from "@/lib/app-settings";
import logoFull from "@/assets/civicsphere-logo-full.png.asset.json";

export function LanguagePicker({ firstLaunch, onClose }: { firstLaunch: boolean; onClose: () => void }) {
  const { lang, setLang, t } = useAppSettings();
  const close = () => { if (firstLaunch) setLang(lang); onClose(); };
  return (
    <Dialog open onOpenChange={(open) => { if (!open) close(); }}>
      <DialogContent className="max-h-[90dvh] overflow-y-auto bg-background p-6 sm:max-w-md" aria-describedby="lang-description">
        <div className="flex flex-col gap-6">
        {firstLaunch && (
          <img src={logoFull.url} alt="CivicSphere NG" className="mx-auto mt-4 w-48" fetchPriority="high" width={834} height={662} />
        )}
        <div>
          <DialogTitle className="text-2xl font-bold">{t("chooseLanguage")}</DialogTitle>
          <DialogDescription id="lang-description" className="mt-1 text-muted-foreground">{t("chooseLanguageHint")}</DialogDescription>
        </div>
        <ul className="grid gap-3">
          {LANGUAGES.map((l) => {
            const selected = l.code === lang && !firstLaunch;
            return (
              <li key={l.code}>
                <Button variant="unstyled"
                  type="button"
                  lang={l.code}
                  aria-pressed={selected}
                  onClick={() => {
                    setLang(l.code);
                    onClose();
                  }}
                  className="flex min-h-16 w-full items-center justify-between rounded-xl border-2 border-border bg-card px-5 text-left text-xl font-semibold hover:border-primary aria-pressed:border-primary aria-pressed:bg-primary aria-pressed:text-primary-foreground"
                >
                  <span>{l.native}</span>
                  {selected && <Check aria-hidden className="size-6" />}
                </Button>
              </li>
            );
          })}
        </ul>
      </div>
      </DialogContent>
    </Dialog>
  );
}
