import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { translateUi, type UiMessageKey } from "@/lib/ui-messages";
import { ReportScreen } from "@/components/report/ReportScreen";

const state = vi.hoisted(() => ({ unit: "SIM-00001", enqueue: vi.fn().mockResolvedValue({}) }));
vi.mock("@/lib/app-settings", () => ({ useAppSettings: () => ({ selectedUnitId: state.unit, t: (key: UiMessageKey) => translateUi("en", key) }) }));
vi.mock("@/hooks/use-report-queue", () => ({ useReportQueue: () => ({ ops: [], receipts: [], syncing: false, lastError: false }) }));
vi.mock("@/lib/report-queue", () => ({ enqueueReport: state.enqueue, discardOp: vi.fn(), syncNow: vi.fn() }));
vi.mock("@tanstack/react-router", () => ({ Link: ({ children }: { children: React.ReactNode }) => <span>{children}</span> }));

function submit(description: string) {
  fireEvent.change(screen.getByLabelText("What happened?"), { target: { value: "queue_management" } });
  fireEvent.change(screen.getByLabelText("Short description"), { target: { value: description } });
  const form = screen.getByRole("button", { name: "Save and send report" }).closest("form");
  if (!form) throw new Error("Missing report form");
  fireEvent.submit(form);
}

describe("report submission rules", () => {
  beforeEach(() => { state.unit = "SIM-00001"; state.enqueue.mockReset(); state.enqueue.mockResolvedValue({}); });
  afterEach(cleanup);
  it("requires the active unit", () => {
    state.unit = "";
    render(<ReportScreen />);
    submit("Long queue");
    expect(state.enqueue).not.toHaveBeenCalled();
  });
  it("accepts 1000 characters without collecting identity", async () => {
    render(<ReportScreen />);
    submit("x".repeat(1000));
    await waitFor(() => expect(state.enqueue).toHaveBeenCalledWith({ pu_id: "SIM-00001", category: "queue_management", description: "x".repeat(1000), has_photo_evidence: false }, []));
  });
  it("rejects descriptions over 1000 characters", () => {
    render(<ReportScreen />);
    submit("x".repeat(1001));
    expect(state.enqueue).not.toHaveBeenCalled();
  });
  it("shows the venue-barrier helper only for Hard to access reports", () => {
    render(<ReportScreen />);
    expect(screen.getByText("Describe what you saw at the place. Do not include names, phone numbers, or anyone's health or disability details.")).toBeVisible();
    expect(screen.queryByText("Describe the barrier at the venue, for example no ramp or steps only.")).not.toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("What happened?"), { target: { value: "accessibility_barrier" } });
    expect(screen.getByText("Describe the barrier at the venue, for example no ramp or steps only.")).toBeVisible();
  });
  it("ends the saving state and retains the form when saving fails", async () => {
    state.enqueue.mockRejectedValue(new Error("Device storage unavailable"));
    render(<ReportScreen />);
    submit("Long queue");
    await waitFor(() => expect(screen.getByRole("button", { name: "Save and send report" })).toBeEnabled());
    expect(screen.getByLabelText("Short description")).toHaveValue("Long queue");
    expect(screen.getByRole("button", { name: "Save and send report" }).querySelector(".animate-spin")).toBeNull();
    expect(screen.getAllByRole("alert").length).toBeGreaterThan(0);
  });
});