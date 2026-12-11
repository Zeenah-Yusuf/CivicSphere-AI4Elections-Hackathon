import { useCallback, useEffect, useRef } from "react";
import type { Lang } from "@/lib/i18n";

export interface RequestStamp { language: Lang; id: number }

/** Only the latest request in the current language may update the screen. */
export function useRequestFreshness(language: Lang) {
  const latest = useRef<RequestStamp>({ language, id: 0 });
  if (latest.current.language !== language) {
    latest.current = { language, id: latest.current.id + 1 };
  }
  const invalidate = useCallback(() => { latest.current.id += 1; }, []);
  const begin = useCallback((): RequestStamp => {
    latest.current = { ...latest.current, id: latest.current.id + 1 };
    return { ...latest.current };
  }, []);
  const isCurrent = useCallback((stamp: RequestStamp) =>
    stamp.language === latest.current.language && stamp.id === latest.current.id, []);
  useEffect(() => invalidate, [invalidate]);
  return { begin, isCurrent, invalidate };
}