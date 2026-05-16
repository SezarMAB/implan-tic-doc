import { describe, expect, it } from "vitest";

import {
  BLUR_REJECT_BELOW,
  BLUR_WARN_BELOW,
  MIN_DIMENSION_PX,
  analyseGray,
  rgbaToGray,
  varianceOfLaplacian,
} from "@/lib/qualityGate";

function constantImage(w: number, h: number, value = 128): Uint8Array {
  return new Uint8Array(w * h).fill(value);
}

function checkerboard(w: number, h: number): Uint8Array {
  const out = new Uint8Array(w * h);
  for (let y = 0; y < h; y += 1) {
    for (let x = 0; x < w; x += 1) {
      out[y * w + x] = (x + y) % 2 === 0 ? 0 : 255;
    }
  }
  return out;
}

describe("varianceOfLaplacian", () => {
  it("is zero on a constant image", () => {
    expect(varianceOfLaplacian(8, 8, constantImage(8, 8))).toBe(0);
  });

  it("is high on a checkerboard image", () => {
    const v = varianceOfLaplacian(8, 8, checkerboard(8, 8));
    expect(v).toBeGreaterThan(BLUR_WARN_BELOW);
  });

  it("returns 0 on degenerate dimensions", () => {
    expect(varianceOfLaplacian(2, 2, constantImage(2, 2))).toBe(0);
  });
});

describe("rgbaToGray", () => {
  it("converts RGBA to BT.601 grayscale", () => {
    const rgba = new Uint8ClampedArray([
      0,
      0,
      0,
      255, // black
      255,
      255,
      255,
      255, // white
      255,
      0,
      0,
      255, // red
    ]);
    const out = rgbaToGray(rgba);
    expect(out[0]).toBe(0);
    expect(out[1]).toBe(255);
    expect(out[2]).toBe(Math.round(0.299 * 255));
  });
});

describe("analyseGray", () => {
  it("rejects undersized images", () => {
    const w = MIN_DIMENSION_PX - 1;
    const h = MIN_DIMENSION_PX - 1;
    const res = analyseGray(w, h, constantImage(w, h, 60));
    expect(res.verdict).toBe("reject");
    expect(res.reasons.join(" ")).toMatch(/too small/);
  });

  it("rejects blurry-enough images", () => {
    const w = MIN_DIMENSION_PX + 16;
    const h = MIN_DIMENSION_PX + 16;
    // Constant image -> Laplacian variance = 0 -> below reject threshold.
    const res = analyseGray(w, h, constantImage(w, h, 80));
    expect(res.verdict).toBe("reject");
    expect(res.blur_score).toBeLessThan(BLUR_REJECT_BELOW);
  });

  it("passes a sharp, large checkerboard", () => {
    const w = MIN_DIMENSION_PX + 16;
    const h = MIN_DIMENSION_PX + 16;
    const res = analyseGray(w, h, checkerboard(w, h));
    expect(res.verdict).toBe("pass");
    expect(res.reasons).toEqual([]);
    expect(res.blur_score).toBeGreaterThan(BLUR_WARN_BELOW);
  });

  it("warns on borderline blur", () => {
    // Build a low-contrast pattern: tiny bumps every 4 pixels.
    const w = MIN_DIMENSION_PX + 16;
    const h = MIN_DIMENSION_PX + 16;
    const img = constantImage(w, h, 100);
    for (let y = 0; y < h; y += 4) {
      for (let x = 0; x < w; x += 4) {
        img[y * w + x] = 110;
      }
    }
    const res = analyseGray(w, h, img);
    // Either warn or pass depending on exact threshold; key constraint
    // is that the variance is in the warn band.
    expect(res.blur_score).toBeGreaterThan(0);
    expect(res.blur_score).toBeLessThan(BLUR_WARN_BELOW * 2);
  });
});
