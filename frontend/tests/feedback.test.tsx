import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { FeedbackControl } from "@/components/FeedbackControl";
import { clear, peek } from "@/lib/feedbackQueue";

const CASE = "11111111-1111-4111-8111-111111111111";

function renderFeedback() {
  return render(<FeedbackControl caseId={CASE} implantIndex={0} />);
}

describe("FeedbackControl", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    clear();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    clear();
  });

  it("POSTs a 'correct' verdict and confirms", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          feedback_event_id: "22222222-2222-4222-8222-222222222222",
          accepted: true,
        }),
        { status: 201, headers: { "content-type": "application/json" } },
      ),
    );

    renderFeedback();
    fireEvent.click(screen.getByTestId("feedback-correct"));
    await waitFor(() => expect(screen.getByTestId("feedback-submitted")).toBeInTheDocument());
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/feedback",
      expect.objectContaining({ method: "POST" }),
    );
    const body = JSON.parse((fetchMock.mock.calls[0]![1] as RequestInit).body as string);
    expect(body).toMatchObject({ case_id: CASE, implant_index: 0, verdict: "correct" });
    expect(peek()).toEqual([]);
  });

  it("retains a failed submission in localStorage and surfaces 'queued'", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(JSON.stringify({ error: "x", message: "5xx" }), { status: 500 }),
    );

    renderFeedback();
    fireEvent.click(screen.getByTestId("feedback-wrong"));
    await waitFor(() => expect(screen.getByTestId("feedback-queued")).toBeInTheDocument());
    const queue = peek();
    expect(queue).toHaveLength(1);
    expect(queue[0]).toMatchObject({ verdict: "wrong", case_id: CASE });
  });

  it("'Correct it' requires manufacturer + system and posts a corrected_label", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          feedback_event_id: "33333333-3333-4333-8333-333333333333",
          accepted: true,
        }),
        { status: 201 },
      ),
    );

    renderFeedback();
    fireEvent.click(screen.getByTestId("feedback-correct-it"));
    expect(screen.getByTestId("correct-it-form")).toBeInTheDocument();

    // Submit button disabled until both fields filled.
    const submit = screen.getByTestId("correct-it-submit") as HTMLButtonElement;
    expect(submit).toBeDisabled();

    await userEvent.type(screen.getByTestId("correct-it-manufacturer"), "Straumann");
    await userEvent.type(screen.getByTestId("correct-it-system"), "BLT");
    expect(submit).toBeEnabled();

    fireEvent.click(submit);
    await waitFor(() => expect(screen.getByTestId("feedback-submitted")).toBeInTheDocument());
    const body = JSON.parse((fetchMock.mock.calls[0]![1] as RequestInit).body as string);
    expect(body).toMatchObject({
      case_id: CASE,
      implant_index: 0,
      verdict: "corrected",
      corrected_label: { manufacturer: "Straumann", system: "BLT" },
    });
  });

  it("replays a queued entry from localStorage on mount", async () => {
    // Seed the queue manually as if a prior failure was stored.
    window.localStorage.setItem(
      "implantic.feedback.queue",
      JSON.stringify([
        {
          case_id: CASE,
          implant_index: 0,
          verdict: "wrong",
          client_id: "stale-1",
          queued_at: "2026-05-16T10:00:00Z",
        },
      ]),
    );
    fetchMock.mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          feedback_event_id: "44444444-4444-4444-8444-444444444444",
          accepted: true,
        }),
        { status: 201 },
      ),
    );

    renderFeedback();

    await waitFor(() => expect(fetchMock).toHaveBeenCalled());
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/feedback",
      expect.objectContaining({ method: "POST" }),
    );
    await waitFor(() => expect(peek()).toEqual([]));
  });

  it("drops queued entries on 4xx replays so we do not retry forever", async () => {
    window.localStorage.setItem(
      "implantic.feedback.queue",
      JSON.stringify([
        {
          case_id: CASE,
          implant_index: 0,
          verdict: "corrected",
          // Intentionally missing corrected_label so backend would 400.
          client_id: "bad-1",
          queued_at: "2026-05-16T10:00:00Z",
        },
      ]),
    );
    fetchMock.mockResolvedValueOnce(
      new Response(JSON.stringify({ error: "invalid_request", message: "bad" }), { status: 400 }),
    );

    renderFeedback();
    await waitFor(() => expect(peek()).toEqual([]));
  });
});
