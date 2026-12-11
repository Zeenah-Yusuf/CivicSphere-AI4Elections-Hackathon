import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AskScreen } from "@/components/ask/AskScreen";
import { AppSettingsProvider } from "@/lib/app-settings";
import { api } from "@/lib/api";
import { translate, type Lang } from "@/lib/i18n";
import { Button } from "@/components/ui/button";
import type { VoiceAskResponse } from "@/lib/api-types";

const observed = vi.hoisted(() => ({ answer: vi.fn() }));
vi.mock("@/components/ask/AnswerCard", () => ({ AnswerCard: ({ res }: { res: VoiceAskResponse }) => { observed.answer(res); return null; } }));
vi.mock("@/components/ask/HoldToTalkButton", () => ({ HoldToTalkButton: ({ onAudio }: { onAudio: (audio: Blob, filename: string) => void }) => <Button onClick={() => onAudio(new Blob(["recording"]), "question.webm")}>Record</Button> }));

afterEach(() => { cleanup(); localStorage.clear(); vi.restoreAllMocks(); observed.answer.mockClear(); });

function open(lang: Lang, confirm: boolean) {
  localStorage.setItem("civicsphere.lang", lang);
  const response: VoiceAskResponse = { transcript: "Where can I vote?", stt_engine: "naijavox", confirm_transcript: confirm, status: "answered", text: "Vote at your registered place.", citation: "INEC", source_id: "CS-002", source_date: "2026-11-27", language: lang, answer_language: lang, answer_review_status: "approved", abstain_reason: null, module: null, score: 1, margin: 0.12, advisories: [], audio_url: null };
  vi.spyOn(api, "voiceAsk").mockResolvedValue(response);
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { mutations: { retry: false } } })}><AppSettingsProvider><AskScreen /></AppSettingsProvider></QueryClientProvider>);
  fireEvent.click(screen.getByRole("button", { name: "Record" }));
  return response;
}

describe("API-controlled local voice confirmation", () => {
  it.each(["en", "pcm", "ha", "yo", "ig"] as const)("requires confirmation for naijavox in %s", async (lang) => {
    const response = open(lang, true);
    const confirm = await screen.findByRole("button", { name: translate(lang, "yes") });
    expect(observed.answer).not.toHaveBeenCalled();
    fireEvent.click(confirm);
    await waitFor(() => expect(observed.answer).toHaveBeenCalledWith(response));
  });

  it("respects confirm_transcript false instead of inventing confirmation", async () => {
    const response = open("en", false);
    await waitFor(() => expect(observed.answer).toHaveBeenCalledWith(response));
  });

  it("editing does not reveal the unconfirmed answer", async () => {
    open("en", true);
    fireEvent.click(await screen.findByRole("button", { name: translate("en", "editTranscript") }));
    expect(observed.answer).not.toHaveBeenCalled();
    expect(screen.getByRole("textbox")).toHaveValue("Where can I vote?");
  });
});