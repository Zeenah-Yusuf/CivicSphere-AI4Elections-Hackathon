import { afterEach, describe, expect, it, vi } from "vitest";
import { HAPTIC_PATTERNS, requestHaptic, vibrate, type HapticKind } from "@/lib/haptics";

const vibration = vi.fn(() => true);
Object.defineProperty(navigator, "vibrate", { configurable: true, value: vibration });

afterEach(() => vibration.mockClear());

describe("haptic feedback", () => {
  it("uses one 60 ms pulse on success", () => {
    vibrate("success", true);
    expect(vibration).toHaveBeenCalledWith(60);
  });

  it("uses two short pulses on a receipt", () => {
    vibrate("receipt", true);
    expect(HAPTIC_PATTERNS.receipt).toEqual([60, 80, 60]);
    expect(vibration).toHaveBeenCalledWith([60, 80, 60]);
  });

  it("uses one 300 ms pulse on an error", () => {
    vibrate("error", true);
    expect(vibration).toHaveBeenCalledWith(300);
  });

  it("does not vibrate when the setting is off", () => {
    expect(vibrate("success", false)).toBe(false);
    expect(vibration).not.toHaveBeenCalled();
  });

  it("announces feedback requests without reading browser globals during import", () => {
    const listener = vi.fn();
    window.addEventListener("civicsphere:haptic", listener);
    const kind: HapticKind = "success";
    requestHaptic(kind);
    expect(listener).toHaveBeenCalledOnce();
    window.removeEventListener("civicsphere:haptic", listener);
  });
});
