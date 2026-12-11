export const HAPTIC_PATTERNS = {
  success: 60,
  receipt: [60, 80, 60],
  error: 300,
};

export type HapticKind = keyof typeof HAPTIC_PATTERNS;
export const HAPTIC_EVENT = "civicsphere:haptic";

export function isHapticKind(value: unknown): value is HapticKind {
  return value === "success" || value === "receipt" || value === "error";
}

/** Request feedback without coupling storage/sync modules to React settings. */
export function requestHaptic(kind: HapticKind) {
  if (typeof window !== "undefined") {
    window.dispatchEvent(new CustomEvent<HapticKind>(HAPTIC_EVENT, { detail: kind }));
  }
}

export function vibrate(kind: HapticKind, enabled: boolean): boolean {
  if (!enabled || typeof navigator === "undefined" || typeof navigator.vibrate !== "function") return false;
  try {
    return navigator.vibrate(HAPTIC_PATTERNS[kind]);
  } catch {
    return false;
  }
}
