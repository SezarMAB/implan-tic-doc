import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "@/App";

function renderApp(initial = "/") {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={qc}>
      <MemoryRouter initialEntries={[initial]}>
        <App />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("HomePage", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("calls /api/health and renders status", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          status: "ok",
          version: "0.2.0",
          research_only: true,
          model_versions: {
            detector: "yolo11-stub-v0",
            classifier: "effnetv2-stub-v0",
            source: "stub",
          },
        }),
        { status: 200, headers: { "content-type": "application/json" } },
      ),
    );

    renderApp("/");
    await waitFor(() => expect(screen.getByTestId("health-ok")).toBeInTheDocument());
    expect(fetchMock).toHaveBeenCalledWith("/api/health", expect.objectContaining({}));
    expect(screen.getByText("0.2.0")).toBeInTheDocument();
    expect(screen.getByText("stub")).toBeInTheDocument();
  });

  it("renders the POC banner on every route", () => {
    fetchMock.mockResolvedValue(new Response("{}", { status: 500 }));
    renderApp("/");
    expect(
      screen.getByText(/POC — not for clinical use, synthetic data only\./),
    ).toBeInTheDocument();
  });

  it("renders an error message when health fails", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(JSON.stringify({ error: "down", message: "backend down" }), { status: 500 }),
    );
    renderApp("/");
    await waitFor(() => expect(screen.getByTestId("health-error")).toBeInTheDocument());
  });
});
