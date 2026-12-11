import { useNavigate } from "@tanstack/react-router";
import { ArrowRight } from "lucide-react";
import { useAppSettings } from "@/lib/app-settings";
import { NEXT_PAGE_TARGETS, setNextPagePrefill, type NextPage } from "@/lib/next-page";
import { requestAskMic } from "@/lib/help-match";
import { Button } from "@/components/ui/button";

/** Large button for the API's next_page. Only ever navigates on tap. */
export function NextPageButton({ next, words, onBeforeGo }: { next: NextPage; words: string; onBeforeGo?: () => void }) {
  const { t } = useAppSettings();
  const navigate = useNavigate();
  const target = NEXT_PAGE_TARGETS[next.page];
  return (
    <Button variant="unstyled" type="button"
      onClick={() => {
        onBeforeGo?.();
        setNextPagePrefill(next, words);
        if (next.page === "ask") requestAskMic();
        void navigate({ to: target.to });
      }}
      className="flex min-h-16 w-full items-center justify-center gap-3 rounded-2xl bg-primary px-5 py-3 text-xl font-bold text-primary-foreground"
    >
      {t(target.label)}<ArrowRight aria-hidden className="size-6 shrink-0" />
    </Button>
  );
}
