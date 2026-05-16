import { describe, expect, it } from "vitest";

import {
  AnalyzeResponse,
  Decision,
  FeedbackRequest,
  HealthResponse,
  ImageQuality,
  POC_BANNER,
} from "@/contract/schemas";

describe("contract zod schemas", () => {
  it("POC_BANNER matches the contract const", () => {
    expect(POC_BANNER).toBe("POC — not for clinical use, synthetic data only.");
  });

  it("Decision and ImageQuality cover the contract enums", () => {
    expect(Decision.options).toEqual(["confident", "review_required", "unknown"]);
    expect(ImageQuality.options).toEqual(["acceptable", "warn", "reject"]);
  });

  it("HealthResponse accepts a valid stub payload", () => {
    const ok = HealthResponse.parse({
      status: "ok",
      version: "0.2.0",
      research_only: true,
      model_versions: {
        detector: "yolo11-stub-v0",
        classifier: "effnetv2-stub-v0",
        source: "stub",
      },
    });
    expect(ok.status).toBe("ok");
  });

  it("HealthResponse rejects research_only:false", () => {
    expect(() =>
      HealthResponse.parse({
        status: "ok",
        version: "0.2.0",
        research_only: false,
        model_versions: {
          detector: "x",
          classifier: "y",
          source: "stub",
        },
      }),
    ).toThrow();
  });

  it("AnalyzeResponse enforces top-3 + POC banner const", () => {
    const base = {
      case_id: "11111111-1111-4111-8111-111111111111",
      status: "ok" as const,
      image_quality: "warn" as const,
      research_only: true as const,
      warning_banner: POC_BANNER,
      implants: [
        {
          index: 0,
          box: [0, 0, 1, 1] as const,
          crop_url: "/api/cases/x/crops/0.png",
          predictions: [
            { manufacturer: "a", system: "b", connection: "c", confidence: 0.33 },
            { manufacturer: "d", system: "e", connection: "f", confidence: 0.33 },
            { manufacturer: "g", system: "h", connection: "i", confidence: 0.34 },
          ],
          decision: "unknown" as const,
          catalog: { look_alikes: [], component_refs: [] },
          explanation: "x",
          warning: POC_BANNER,
        },
      ],
      model_versions: { detector: "d", classifier: "c", source: "stub" as const },
      created_at: "2026-05-16T14:02:00Z",
    };
    AnalyzeResponse.parse(base);

    // 2 predictions instead of 3 must fail.
    const onlyImplant = base.implants[0]!;
    const tooFew = {
      ...base,
      implants: [{ ...onlyImplant, predictions: onlyImplant.predictions.slice(0, 2) }],
    };
    expect(() => AnalyzeResponse.parse(tooFew)).toThrow();

    // Wrong banner must fail.
    const badBanner = { ...base, warning_banner: "Research use only" };
    expect(() => AnalyzeResponse.parse(badBanner)).toThrow();
  });

  it("FeedbackRequest requires corrected_label when verdict='corrected'", () => {
    expect(() =>
      FeedbackRequest.parse({
        case_id: "11111111-1111-4111-8111-111111111111",
        implant_index: 0,
        verdict: "corrected",
      }),
    ).toThrow();

    FeedbackRequest.parse({
      case_id: "11111111-1111-4111-8111-111111111111",
      implant_index: 0,
      verdict: "corrected",
      corrected_label: { manufacturer: "x", system: "y" },
    });
  });
});
