import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { PocBanner } from "@/components/PocBanner";
import type { AnalyzeResponse, Decision, Implant } from "@/contract/schemas";
import { ResultPage } from "@/pages/ResultPage";
import { queryClient } from "@/queryClient";

const POC_BANNER = "POC — not for clinical use, synthetic data only.";

function makeImplant(overrides: Partial<Implant>): Implant {
  return {
    index: 0,
    box: [0, 0, 1, 1],
    crop_url: "/api/cases/x/crops/0.png",
    predictions: [
      {
        manufacturer: "Stub Manufacturer A",
        system: "Stub System A",
        connection: "internal hex",
        confidence: 0.75,
      },
      {
        manufacturer: "Stub Manufacturer B",
        system: "Stub System B",
        connection: "internal hex",
        confidence: 0.15,
      },
      {
        manufacturer: "Stub Manufacturer C",
        system: "Stub System C",
        connection: "conical",
        confidence: 0.1,
      },
    ],
    decision: "confident",
    catalog: { look_alikes: [], component_refs: [] },
    explanation:
      "Closest match: Stub Manufacturer A Stub System A (high confidence). Connection family: internal hex. " +
      POC_BANNER,
    warning: POC_BANNER,
    ...overrides,
  };
}

function seed(caseId: string, override: Partial<AnalyzeResponse> = {}): AnalyzeResponse {
  const data: AnalyzeResponse = {
    case_id: caseId,
    status: "ok",
    image_quality: "acceptable",
    research_only: true,
    warning_banner: POC_BANNER,
    implants: [makeImplant({})],
    model_versions: { detector: "yolo11-stub-v0", classifier: "effnetv2-stub-v0", source: "stub" },
    created_at: "2026-05-16T14:02:00Z",
    ...override,
  };
  queryClient.setQueryData(["case", caseId], data);
  return data;
}

function renderAt(caseId: string) {
  const qc = new QueryClient();
  return render(
    <QueryClientProvider client={qc}>
      <MemoryRouter initialEntries={[`/result/${caseId}`]}>
        <PocBanner />
        <Routes>
          <Route path="/result/:caseId" element={<ResultPage />} />
          <Route path="/upload" element={<div data-testid="upload-page" />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("ResultPage", () => {
  it("renders POC banner above the result", () => {
    seed("11111111-1111-4111-8111-111111111111");
    renderAt("11111111-1111-4111-8111-111111111111");
    expect(screen.getByText(POC_BANNER)).toBeInTheDocument();
  });

  it("renders top-3 with confidence bars and explanation for confident result", () => {
    seed("22222222-2222-4222-8222-222222222222");
    renderAt("22222222-2222-4222-8222-222222222222");
    expect(screen.getByTestId("decision-confident")).toBeInTheDocument();
    expect(screen.getByTestId("prediction-1")).toHaveTextContent(
      /Stub Manufacturer A Stub System A/,
    );
    expect(screen.getByTestId("prediction-2")).toBeInTheDocument();
    expect(screen.getByTestId("prediction-3")).toBeInTheDocument();
    expect(screen.getByTestId("explanation")).toHaveTextContent(/Closest match/);
  });

  it("never surfaces prediction names on the unknown path", () => {
    seed("33333333-3333-4333-8333-333333333333", {
      implants: [
        makeImplant({
          decision: "unknown",
          predictions: [
            { manufacturer: "SECRET A", system: "SECRET-1", connection: "x", confidence: 0.3 },
            { manufacturer: "SECRET B", system: "SECRET-2", connection: "x", confidence: 0.28 },
            { manufacturer: "SECRET C", system: "SECRET-3", connection: "x", confidence: 0.22 },
          ],
          explanation: "Confidence is too low to suggest a system. " + POC_BANNER,
        }),
      ],
    });
    renderAt("33333333-3333-4333-8333-333333333333");
    expect(screen.getByTestId("unknown-state")).toBeInTheDocument();
    // Safety invariant: low-confidence prediction names MUST NOT appear.
    expect(screen.queryByText(/SECRET/)).toBeNull();
    expect(screen.queryByTestId("prediction-1")).toBeNull();
  });

  it("renders multiple implants for a multi-implant case", () => {
    const a = makeImplant({ index: 0, decision: "confident" });
    const b = makeImplant({ index: 1, decision: "review_required" });
    seed("44444444-4444-4444-8444-444444444444", { implants: [a, b] });
    renderAt("44444444-4444-4444-8444-444444444444");
    expect(screen.getByTestId("implant-0")).toBeInTheDocument();
    expect(screen.getByTestId("implant-1")).toBeInTheDocument();
    expect(screen.getByTestId("decision-confident")).toBeInTheDocument();
    expect(screen.getByTestId("decision-review_required")).toBeInTheDocument();
  });

  it("redirects to /upload when no cached result", async () => {
    queryClient.removeQueries({ queryKey: ["case", "55555555-5555-4555-8555-555555555555"] });
    renderAt("55555555-5555-4555-8555-555555555555");
    await waitFor(() => expect(screen.getByTestId("upload-page")).toBeInTheDocument());
  });

  it("renders no-implants notice for status=no_implants_detected", () => {
    seed("66666666-6666-4666-8666-666666666666", { status: "no_implants_detected", implants: [] });
    renderAt("66666666-6666-4666-8666-666666666666");
    expect(screen.getByTestId("no-implants")).toBeInTheDocument();
  });

  it("falls back to placeholder if the crop image fails to load", async () => {
    seed("77777777-7777-4777-8777-777777777777");
    renderAt("77777777-7777-4777-8777-777777777777");
    const img = screen.getByTestId("crop-image") as HTMLImageElement;
    // Force the onError handler.
    img.dispatchEvent(new Event("error"));
    await waitFor(() => expect(screen.getByTestId("crop-placeholder")).toBeInTheDocument());
  });

  it.skip("smoke — uses Decision union", () => {
    const d: Decision = "confident";
    void d;
  });

  it.skip("smoke — silence vi unused import", () => {
    vi.fn();
  });
});
