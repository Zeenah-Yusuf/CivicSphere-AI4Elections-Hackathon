import { act, cleanup, fireEvent, render, renderHook, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { afterEach, describe, expect, it, vi } from "vitest";
import { useRequestFreshness } from "@/hooks/use-request-freshness";
import { AppSettingsProvider, useAppSettings } from "@/lib/app-settings";
import { api } from "@/lib/api";
import type { AskResponse, VoiceAskResponse, VoiceTranscribeResponse } from "@/lib/api-types";
import type { Lang } from "@/lib/i18n";
import { AskScreen } from "@/components/ask/AskScreen";
import { HelpScreen } from "@/components/help/HelpScreen";
import { Button } from "@/components/ui/button";

vi.mock("@tanstack/react-router", () => ({ useNavigate: () => vi.fn() }));
vi.mock("@/components/ask/HoldToTalkButton", () => ({ HoldToTalkButton: ({ onAudio, onRecordingStart }: { onAudio: (audio: Blob, filename: string) => void; onRecordingStart?: () => void }) => <Button onClick={() => { onRecordingStart?.(); onAudio(new Blob(["recording"]), "question.webm"); }}>Record</Button> }));

const answer = (text: string, language: Lang = "en"): AskResponse => ({ status: "answered", text, citation: "INEC", source_id: "CS-002", source_date: "2026-11-27", language, answer_language: language, answer_review_status: "approved", abstain_reason: null, module: null, score: 1, margin: 0.12, advisories: [], audio_url: null });
function deferred<T>() {
  let resolve: ((value: T) => void) | undefined;
  const promise = new Promise<T>((done) => { resolve = done; });
  return { promise, resolve: (value: T) => resolve?.(value) };
}
function LanguageControl() {
  const { setLang } = useAppSettings();
  return <><Button onClick={() => setLang("ha")}>Hausa</Button><Button onClick={() => setLang("en")}>English</Button></>;
}
function open(component: React.ReactNode) {
  localStorage.setItem("civicsphere.lang", "en");
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })}><AppSettingsProvider><LanguageControl />{component}</AppSettingsProvider></QueryClientProvider>);
}
afterEach(() => { cleanup(); localStorage.clear(); vi.restoreAllMocks(); });

describe("request freshness", () => {
  it("invalidates old language requests even after changing back", () => {
    const { result, rerender } = renderHook(({ language }: { language: Lang }) => useRequestFreshness(language), { initialProps: { language: "en" as Lang } });
    const old = result.current.begin();
    rerender({ language: "ha" });
    expect(result.current.begin().language).toBe("ha");
    rerender({ language: "en" });
    expect(result.current.isCurrent(old)).toBe(false);
  });
  it("allows only the latest question to update the screen", () => {
    const { result } = renderHook(() => useRequestFreshness("en"));
    const first = result.current.begin();
    const second = result.current.begin();
    expect(result.current.isCurrent(first)).toBe(false);
    expect(result.current.isCurrent(second)).toBe(true);
  });
  it("Ask sends the current language, clears old answers, and displays unchanged API text", async () => {
    const ask = vi.spyOn(api, "ask").mockResolvedValueOnce(answer("First answer."));
    const late = deferred<AskResponse>();
    ask.mockImplementationOnce(() => late.promise).mockResolvedValueOnce(answer("  Amsa: ɗaya\n  biyu!  ", "ha"));
    open(<AskScreen />);
    fireEvent.change(screen.getByRole("textbox"), { target: { value: "First question" } });
    fireEvent.submit(screen.getByRole("textbox").closest("form") as HTMLFormElement);
    await screen.findByText("First answer.");
    fireEvent.change(screen.getByRole("textbox"), { target: { value: "Second question" } });
    fireEvent.submit(screen.getByRole("textbox").closest("form") as HTMLFormElement);
    expect(screen.queryByText("First answer.")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Hausa" }));
    await act(async () => late.resolve(answer("Stale English answer")));
    expect(screen.queryByText("Stale English answer")).not.toBeInTheDocument();
    await waitFor(() => expect(screen.getByRole("textbox").closest("form")?.querySelector('[type="submit"]')).toBeEnabled());
    fireEvent.submit(screen.getByRole("textbox").closest("form") as HTMLFormElement);
    await waitFor(() => expect(ask).toHaveBeenLastCalledWith({ text: "Second question", language: "ha" }));
    const displayed = await screen.findByText("Amsa: ɗaya biyu!");
    expect(displayed.textContent).toBe("  Amsa: ɗaya\n  biyu!  ");
    fireEvent.click(screen.getByRole("button", { name: "English" }));
    expect(screen.queryByText("Amsa: ɗaya biyu!")).not.toBeInTheDocument();
  });
  it("Ask clears a voice transcript on language change and sends new voice requests in that language", async () => {
    const voice = vi.spyOn(api, "voiceAsk").mockResolvedValue({ ...answer("Voice answer"), transcript: "Old transcript", confirm_transcript: false } as VoiceAskResponse);
    open(<AskScreen />);
    fireEvent.click(screen.getByRole("button", { name: "Record" }));
    await screen.findByText("Voice answer");
    fireEvent.click(screen.getByRole("button", { name: "Hausa" }));
    expect(screen.queryByText("Voice answer")).not.toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Transcript" })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Record" }));
    await waitFor(() => expect(voice).toHaveBeenLastCalledWith(expect.objectContaining({ language: "ha" })));
  });
  it("Help me discards late transcripts and uses the current language for transcription and follow-up Ask", async () => {
    const old = deferred<VoiceTranscribeResponse>();
    const transcribe = vi.spyOn(api, "voiceTranscribe").mockImplementationOnce(() => old.promise).mockResolvedValueOnce({ transcript: "Where do I vote?", language: "ha", next_page: null });
    const ask = vi.spyOn(api, "ask").mockResolvedValue(answer("Current Hausa answer", "ha"));
    open(<HelpScreen />);
    fireEvent.click(screen.getByRole("button", { name: "Record" }));
    fireEvent.click(screen.getByRole("button", { name: "Hausa" }));
    await act(async () => old.resolve({ transcript: "Old spoken question", language: "en", next_page: null }));
    expect(screen.queryByText(/Old spoken question/)).not.toBeInTheDocument();
    expect(ask).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "Record" }));
    await screen.findByText("Current Hausa answer");
    expect(transcribe).toHaveBeenLastCalledWith(expect.objectContaining({ language: "ha" }));
    expect(ask).toHaveBeenLastCalledWith({ text: "Where do I vote?", language: "ha" });
    fireEvent.click(screen.getByRole("button", { name: "English" }));
    expect(screen.queryByText("Current Hausa answer")).not.toBeInTheDocument();
    expect(screen.queryByText(/Where do I vote/)).not.toBeInTheDocument();
  });
});