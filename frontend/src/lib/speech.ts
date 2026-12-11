// Read text aloud with the browser's speech synthesis, only when a voice for the language exists.
import type { Lang } from "./i18n";

const PREFIX: Record<Lang, string[]> = { en: ["en"], pcm: ["pcm"], ha: ["ha"], yo: ["yo"], ig: ["ig"] };

export function speak(text: string, lang: Lang): boolean {
  if (typeof window === "undefined" || !("speechSynthesis" in window)) return false;
  const synth = window.speechSynthesis;
  const voice = synth.getVoices().find((v) => PREFIX[lang].some((p) => v.lang.toLowerCase().startsWith(p)));
  if (!voice) return false;
  synth.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.voice = voice;
  u.lang = voice.lang;
  synth.speak(u);
  return true;
}

export function stopSpeaking() {
  if (typeof window !== "undefined" && "speechSynthesis" in window) window.speechSynthesis.cancel();
}
