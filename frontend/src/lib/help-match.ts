// Pure matching of a spoken transcript against the visible fixed options.
export function normalize(text: string): string {
  return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, " ").replace(/\s+/g, " ").trim();
}

/** Returns the one option the transcript clearly names, or null when none or several match. */
export function matchOption(transcript: string, options: readonly string[]): string | null {
  const said = normalize(transcript);
  if (!said) return null;
  const exact = options.filter((o) => normalize(o) === said);
  if (exact.length === 1) return exact[0] ?? null;
  if (exact.length > 1) return null;
  const padded = ` ${said} `;
  const contained = options.filter((o) => { const n = normalize(o); return n.length > 0 && padded.includes(` ${n} `); });
  if (contained.length === 1) return contained[0] ?? null;
  if (contained.length > 1) {
    // Prefer the longest when one option fully contains the others ("Kano" vs "Kano Municipal").
    const sorted = [...contained].sort((a, b) => normalize(b).length - normalize(a).length);
    const top = sorted[0];
    return top && sorted.slice(1).every((o) => normalize(top).includes(normalize(o))) ? top : null;
  }
  return null;
}

export type HelpAction = "unit" | "ask" | "report" | "rumour" | "track";
export interface HelpChoice { state: string; lga: string; action: HelpAction }
const KEY = "civicsphere.help";

export function saveHelpChoice(choice: HelpChoice) {
  try { localStorage.setItem(KEY, JSON.stringify(choice)); } catch { /* storage unavailable */ }
}
export function loadHelpChoice(): HelpChoice | null {
  try {
    const raw = localStorage.getItem(KEY);
    const v = raw ? (JSON.parse(raw) as Partial<HelpChoice>) : null;
    return v && typeof v.state === "string" && typeof v.lga === "string" && typeof v.action === "string" ? (v as HelpChoice) : null;
  } catch { return null; }
}

// One-shot flag so Ask opens with the microphone button focused.
let micReady = false;
export const requestAskMic = () => { micReady = true; };
export const takeAskMic = () => { const v = micReady; micReady = false; return v; };
