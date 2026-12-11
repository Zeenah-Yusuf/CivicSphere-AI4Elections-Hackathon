import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { AlertTriangle, X } from "lucide-react";
import { clearApiError, onApiError, type ApiError } from "@/lib/api";
import { useAppSettings } from "@/lib/app-settings";
import type { MessageKey } from "@/lib/i18n";

const MESSAGE: Record<ApiError["kind"], MessageKey> = {
  network: "errorNetwork",
  rate_limited: "errorRateLimited",
  server: "errorServer",
  http: "errorServer",
  auth: "errorAuth",
  unavailable: "errorUnavailable",
  validation: "errorValidation",
};

export function ApiErrorBanner() {
  const { t } = useAppSettings();
  const [error, setError] = useState<ApiError | null>(null);
  const [offline, setOffline] = useState(false);

  useEffect(() => {
    const off = onApiError(setError);
    const update = () => setOffline(!navigator.onLine);
    update();
    window.addEventListener("online", update);
    window.addEventListener("offline", update);
    return () => {
      off();
      window.removeEventListener("online", update);
      window.removeEventListener("offline", update);
    };
  }, []);

  const message = error ? t(MESSAGE[error.kind]) : offline ? t("offline") : null;

  return (
    <div role="alert" aria-live="assertive" className="empty:hidden">
      {message && (
        <div className="flex items-start gap-3 border-b-2 border-warning-border bg-warning px-4 py-3 text-warning-foreground">
          <AlertTriangle aria-hidden className="mt-0.5 size-6 shrink-0" />
          <p className="min-w-0 flex-1 font-medium">{message}</p>
          {error && (
            <Button variant="unstyled" type="button" onClick={clearApiError} aria-label={t("dismiss")} className="tap-target -my-2 rounded-full">
              <X aria-hidden className="size-6" />
            </Button>
          )}
        </div>
      )}
    </div>
  );
}
