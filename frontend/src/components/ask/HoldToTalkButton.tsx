import { useEffect, useId, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Mic } from "lucide-react";
import { useAppSettings } from "@/lib/app-settings";
import { useVoiceWait } from "@/hooks/use-voice-wait";

const MAX_AUDIO_BYTES = 2 * 1024 * 1024;
const MIME_TYPES = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4"];
const VOICE_CONSENT_KEY = "civicsphere.voice-consent";
type VoiceConsent = "accepted" | "declined" | null;

function readVoiceConsent(): VoiceConsent {
  try {
    const value = localStorage.getItem(VOICE_CONSENT_KEY);
    return value === "accepted" || value === "declined" ? value : null;
  } catch {
    return null;
  }
}

interface HoldToTalkButtonProps {
  disabled: boolean;
  onAudio: (audio: Blob, filename: string) => void;
  onUnavailable: () => void;
  onError: (reason: "recording" | "too_large") => void;
  onRecordingStart?: () => void;
  autoFocus?: boolean;
  processing?: boolean;
}

export function HoldToTalkButton({ disabled, onAudio, onUnavailable, onError, onRecordingStart, autoFocus = false, processing = false }: HoldToTalkButtonProps) {
  const { t, voiceEnabled, setVoiceEnabled, haptics } = useAppSettings();
  const callbacks = useRef({ onAudio, onError, onUnavailable });
  callbacks.current = { onAudio, onError, onUnavailable };
  const slow = useVoiceWait(processing);
  const hintId = useId();
  const [supported, setSupported] = useState(false);
  const [recording, setRecording] = useState(false);
  const [consent, setConsent] = useState<VoiceConsent>(null);
  const [consentOpen, setConsentOpen] = useState(false);
  const held = useRef(false);
  const starting = useRef(false);
  const mounted = useRef(true);
  const recorder = useRef<MediaRecorder | null>(null);
  const stream = useRef<MediaStream | null>(null);
  const chunks = useRef<Blob[]>([]);
  const buttonRef = useRef<HTMLButtonElement>(null);
  useEffect(() => { if (autoFocus && supported && voiceEnabled) buttonRef.current?.focus(); }, [autoFocus, supported, voiceEnabled]);

  useEffect(() => {
    mounted.current = true;
    setConsent(readVoiceConsent());
    const ok = Boolean(navigator.mediaDevices && "MediaRecorder" in window);
    setSupported(ok);
    if (!ok) onUnavailable();
    return () => {
      mounted.current = false;
      held.current = false;
      if (recorder.current?.state === "recording") recorder.current.stop();
      stream.current?.getTracks().forEach((track) => track.stop());
    };
  }, []);

  const stop = () => {
    held.current = false;
    if (recorder.current?.state === "recording") {
      if (haptics && typeof navigator.vibrate === "function") {
        try { navigator.vibrate([20, 40, 20]); } catch { /* unsupported feedback is silent */ }
      }
      recorder.current.stop();
    }
  };

  const start = async () => {
    if (disabled || !voiceEnabled || held.current || starting.current || recording) return;
    if (consent === null) {
      setConsentOpen(true);
      return;
    }
    held.current = true;
    starting.current = true;
    onRecordingStart?.();
    try {
      const media = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (!held.current || !mounted.current) {
        media.getTracks().forEach((track) => track.stop());
        return;
      }
      stream.current = media;
      chunks.current = [];
      const mimeType = MIME_TYPES.find((type) => MediaRecorder.isTypeSupported(type));
      const mediaRecorder = mimeType ? new MediaRecorder(media, { mimeType }) : new MediaRecorder(media);
      recorder.current = mediaRecorder;
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) chunks.current.push(event.data);
      };
      mediaRecorder.onstop = () => {
        media.getTracks().forEach((track) => track.stop());
        stream.current = null;
        recorder.current = null;
        if (mounted.current) setRecording(false);
        const audio = new Blob(chunks.current, { type: mediaRecorder.mimeType || "audio/webm" });
        if (!mounted.current) return;
        if (!audio.size) callbacks.current.onError("recording");
        else if (audio.size > MAX_AUDIO_BYTES) callbacks.current.onError("too_large");
        else callbacks.current.onAudio(audio, mediaRecorder.mimeType.includes("mp4") ? "question.mp4" : "question.webm");
      };
      mediaRecorder.onerror = () => {
        media.getTracks().forEach((track) => track.stop());
        if (mounted.current) callbacks.current.onError("recording");
      };
      mediaRecorder.start();
      setRecording(true);
    } catch (error) {
      held.current = false;
      if (!mounted.current) return;
      if (error instanceof DOMException && (error.name === "NotFoundError" || error.name === "NotAllowedError")) {
        callbacks.current.onUnavailable();
      } else {
        callbacks.current.onError("recording");
      }
    } finally {
      starting.current = false;
    }
  };

  const rememberConsent = (choice: Exclude<VoiceConsent, null>) => {
    try {
      localStorage.setItem(VOICE_CONSENT_KEY, choice);
    } catch {
      /* storage unavailable */
    }
    setConsent(choice);
    setVoiceEnabled(choice === "accepted");
    setConsentOpen(false);
  };

  const pointerDown = (event: PointerEvent<HTMLButtonElement>) => {
    event.preventDefault();
    if (disabled || !voiceEnabled) return;
    if (haptics && typeof navigator.vibrate === "function") {
      try { navigator.vibrate(30); } catch { /* unsupported feedback is silent */ }
    }
    if (consent === null) {
      setConsentOpen(true);
      return;
    }
    event.currentTarget.setPointerCapture(event.pointerId);
    void start();
  };
  const keyDown = (event: KeyboardEvent<HTMLButtonElement>) => {
    if ((event.key === " " || event.key === "Enter") && !event.repeat) {
      event.preventDefault();
      void start();
    }
  };
  const keyUp = (event: KeyboardEvent<HTMLButtonElement>) => {
    if (event.key === " " || event.key === "Enter") {
      event.preventDefault();
      stop();
    }
  };

  return (
    <>
      <div className="flex flex-col items-center gap-2 py-2">
        <Button variant="unstyled"
          ref={buttonRef}
          type="button"
          aria-label={recording ? t("listening") : t("holdToTalk")}
          aria-pressed={recording}
          aria-describedby={hintId}
          disabled={disabled || !supported || !voiceEnabled}
          onPointerDown={pointerDown}
          onPointerUp={stop}
          onPointerCancel={stop}
          onLostPointerCapture={stop}
          onKeyDown={keyDown}
          onKeyUp={keyUp}
          onBlur={stop}
          onContextMenu={(event) => event.preventDefault()}
          className={`flex size-28 touch-none select-none items-center justify-center rounded-full border-4 border-primary disabled:opacity-60 ${recording ? "animate-pulse bg-accent text-accent-foreground" : "bg-primary text-primary-foreground"}`}
        >
          <Mic aria-hidden className="size-12 shrink-0" />
        </Button>
        <p aria-hidden className="text-center text-lg font-bold">{recording ? t("listening") : t("holdToTalk")}</p>
        <p id={hintId} className="text-center text-sm text-muted-foreground">{t("holdToTalkHint")}</p>
        {slow && <p role="status" className="text-center text-sm text-muted-foreground">{t("voiceSlow")}</p>}
        <p role="status" aria-live="polite" className={`min-h-7 text-center font-bold ${recording ? "animate-pulse text-primary" : ""}`}>
          {recording ? t("listening") : ""}
        </p>
      </div>

      <Dialog open={consentOpen} onOpenChange={setConsentOpen}>
        <DialogContent className="max-w-md rounded-2xl border-2 border-border bg-card">
          <DialogHeader>
            <DialogTitle className="pr-10 text-2xl leading-tight">{t("voiceConsentTitle")}</DialogTitle>
            <DialogDescription className="pt-2 text-base text-foreground">{t("voiceConsentText")}</DialogDescription>
          </DialogHeader>
          <DialogFooter className="gap-3 sm:space-x-0">
            <Button type="button" variant="outline" onClick={() => rememberConsent("declined")} className="min-h-14 w-full whitespace-normal px-4 py-3 text-lg sm:w-auto">
              {t("voiceConsentType")}
            </Button>
            <Button type="button" onClick={() => rememberConsent("accepted")} className="min-h-14 w-full whitespace-normal px-4 py-3 text-lg sm:w-auto">
              {t("voiceConsentAccept")}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  );
}
