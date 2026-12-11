import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "@/lib/api";
import { useVoiceWait } from "@/hooks/use-voice-wait";

afterEach(() => { cleanup(); vi.useRealTimers(); vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe("voice fallback timing", () => {
  it.each(["voiceAsk", "voiceTranscribe"] as const)("%s waits up to 60 seconds", async (method) => {
    const timeout = vi.spyOn(AbortSignal, "timeout");
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(new Response(JSON.stringify({ transcript: "Lagos", stt_engine: "naijavox" })));
    vi.stubGlobal("fetch", fetchMock);
    await api[method]({ audio: new Blob(["recording"]), language: "ha" });
    expect(timeout).toHaveBeenCalledWith(60_000);
    const call = fetchMock.mock.calls[0];
    if (!call || !(call[0] instanceof URL) || !(call[1]?.body instanceof FormData)) throw new Error("Missing voice request");
    expect(call[0].pathname).toBe(method === "voiceAsk" ? "/v1/voice/ask" : "/v1/voice/transcribe");
    const form = call[1].body;
    expect(form.get("language")).toBe("ha");
  });

  it("keeps typed requests at 15 seconds", async () => {
    const timeout = vi.spyOn(AbortSignal, "timeout");
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("{}")));
    await api.ask({ text: "Where can I vote?", language: "en" });
    expect(timeout).toHaveBeenCalledWith(15_000);
  });

  it("shows slow state only after 5 seconds and resets for each request", () => {
    vi.useFakeTimers();
    const { result, rerender } = renderHook(({ pending }) => useVoiceWait(pending), { initialProps: { pending: true } });
    act(() => vi.advanceTimersByTime(4_999));
    expect(result.current).toBe(false);
    act(() => vi.advanceTimersByTime(1));
    expect(result.current).toBe(true);
    rerender({ pending: false });
    expect(result.current).toBe(false);
    rerender({ pending: true });
    expect(result.current).toBe(false);
    act(() => vi.advanceTimersByTime(5_000));
    expect(result.current).toBe(true);
  });

  it("cancels the slow notice when a reply or error arrives before 5 seconds", () => {
    vi.useFakeTimers();
    const { result, rerender } = renderHook(({ pending }) => useVoiceWait(pending), { initialProps: { pending: true } });
    act(() => vi.advanceTimersByTime(2_000));
    rerender({ pending: false });
    act(() => vi.advanceTimersByTime(5_000));
    expect(result.current).toBe(false);
  });
});