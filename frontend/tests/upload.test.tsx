import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { PocBanner } from "@/components/PocBanner";
import { UploadPage } from "@/pages/UploadPage";
import type * as QualityModule from "@/lib/qualityGate";

// The upload page spawns a Web Worker for the in-browser quality gate
// (T2.3). Vitest's jsdom env doesn't ship Worker; mock the helper so the
// tests focus on the upload flow.
vi.mock("@/lib/qualityGate", async () => {
  const actual = await vi.importActual<typeof QualityModule>("@/lib/qualityGate");
  return {
    ...actual,
    runQualityGate: vi.fn(async () => ({
      verdict: "pass" as const,
      reasons: [],
      blur_score: 200,
      min_dimension_px: 512,
      width: 512,
      height: 768,
    })),
  };
});

function renderUpload() {
  const qc = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={qc}>
      <MemoryRouter initialEntries={["/upload"]}>
        <PocBanner />
        <Routes>
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/result/:caseId" element={<div data-testid="result-page" />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("UploadPage", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubGlobal("fetch", fetchMock);
    // jsdom doesn't ship URL.createObjectURL.
    if (!URL.createObjectURL) {
      Object.defineProperty(URL, "createObjectURL", {
        value: () => "blob:preview",
        configurable: true,
      });
      Object.defineProperty(URL, "revokeObjectURL", { value: () => undefined, configurable: true });
    }
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("rejects non-image files", async () => {
    renderUpload();
    const input = screen.getByTestId("dropzone-input") as HTMLInputElement;
    const bad = new File([new Uint8Array(10)], "doc.pdf", { type: "application/pdf" });
    // `userEvent.upload` honours the input's `accept` filter and would
    // silently drop a non-image — but the dropzone is ALSO reachable via
    // drag-and-drop where the browser does not enforce the filter, so the
    // component's own MIME check is what we are testing. Use fireEvent to
    // simulate that path.
    Object.defineProperty(input, "files", { value: [bad], configurable: true });
    fireEvent.change(input);
    expect(await screen.findByTestId("reject")).toHaveTextContent(/PNG or JPEG/i);
  });

  it("stages a valid PNG and previews it", async () => {
    renderUpload();
    const input = screen.getByTestId("dropzone-input") as HTMLInputElement;
    const good = new File([new Uint8Array(64)], "fix.png", { type: "image/png" });
    await userEvent.upload(input, good);

    const preview = await screen.findByTestId("preview");
    expect(preview).toHaveTextContent("fix.png");
    expect(screen.getByTestId("analyze-button")).toBeEnabled();
  });

  it("POSTs to /api/analyze on Analyze and navigates to /result/:caseId", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          case_id: "11111111-1111-4111-8111-111111111111",
          status: "ok",
          image_quality: "warn",
          research_only: true,
          warning_banner: "POC — not for clinical use, synthetic data only.",
          implants: [
            {
              index: 0,
              box: [0, 0, 1, 1],
              crop_url: "/api/cases/x/crops/0.png",
              predictions: [
                { manufacturer: "a", system: "b", connection: "c", confidence: 0.4 },
                { manufacturer: "d", system: "e", connection: "f", confidence: 0.35 },
                { manufacturer: "g", system: "h", connection: "i", confidence: 0.25 },
              ],
              decision: "unknown",
              catalog: { look_alikes: [], component_refs: [] },
              explanation: "x",
              warning: "POC — not for clinical use, synthetic data only.",
            },
          ],
          model_versions: {
            detector: "yolo11-stub-v0",
            classifier: "effnetv2-stub-v0",
            source: "stub",
          },
          created_at: "2026-05-16T14:02:00Z",
        }),
        { status: 200, headers: { "content-type": "application/json" } },
      ),
    );

    renderUpload();
    const input = screen.getByTestId("dropzone-input") as HTMLInputElement;
    const good = new File([new Uint8Array(64)], "fix.png", { type: "image/png" });
    await userEvent.upload(input, good);
    fireEvent.click(screen.getByTestId("analyze-button"));

    await waitFor(() => expect(screen.getByTestId("result-page")).toBeInTheDocument());
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/analyze",
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("shows an error when /api/analyze fails", async () => {
    fetchMock.mockResolvedValueOnce(
      new Response(JSON.stringify({ error: "x", message: "bad" }), { status: 500 }),
    );
    renderUpload();
    const input = screen.getByTestId("dropzone-input") as HTMLInputElement;
    const good = new File([new Uint8Array(64)], "fix.png", { type: "image/png" });
    await userEvent.upload(input, good);
    fireEvent.click(screen.getByTestId("analyze-button"));
    expect(await screen.findByTestId("analyze-error")).toHaveTextContent("bad");
  });
});
