import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { HistoryPage } from "@/pages/HistoryPage";

function renderHistory() {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={qc}>
      <MemoryRouter initialEntries={["/history"]}>
        <Routes>
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/result/:caseId" element={<div data-testid="result-page" />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("HistoryPage", () => {
  const fetchMock = vi.fn();
  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
  });
  afterEach(() => vi.unstubAllGlobals());

  it("renders the empty state when /cases returns []", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(JSON.stringify({ items: [], next_cursor: null }), { status: 200 }),
    );
    renderHistory();
    await waitFor(() => expect(screen.getByTestId("history-empty")).toBeInTheDocument());
  });

  it("renders rows for each returned case", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          items: [
            {
              case_id: "11111111-1111-4111-8111-111111111111",
              created_at: "2026-05-16T14:00:00Z",
              image_quality: "acceptable",
              implant_count: 1,
              top_decision: "confident",
              top_prediction_label: "Stub Manufacturer A Stub System A",
            },
            {
              case_id: "22222222-2222-4222-8222-222222222222",
              created_at: "2026-05-16T14:05:00Z",
              image_quality: "warn",
              implant_count: 1,
              top_decision: "unknown",
              top_prediction_label: "unknown",
            },
          ],
          next_cursor: null,
        }),
        { status: 200 },
      ),
    );
    renderHistory();
    await waitFor(() => expect(screen.getByTestId("history-table")).toBeInTheDocument());
    expect(
      screen.getByTestId("history-row-11111111-1111-4111-8111-111111111111"),
    ).toHaveTextContent("Stub Manufacturer A Stub System A");
    expect(
      screen.getByTestId("history-row-22222222-2222-4222-8222-222222222222"),
    ).toHaveTextContent(/unknown/i);
  });

  it("surfaces an error when /cases fails", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(JSON.stringify({ error: "x", message: "down" }), { status: 500 }),
    );
    renderHistory();
    await waitFor(() => expect(screen.getByTestId("history-error")).toBeInTheDocument());
  });
});
