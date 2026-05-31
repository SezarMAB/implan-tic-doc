// Image quality heuristic. Two checks, both fast:
//
//   1. Minimum dimension — anything below `MIN_DIMENSION_PX` is rejected
//      because the detector at MVP resolution cannot find structure.
//   2. Variance of Laplacian — a classic blur metric. We convolve a 3x3
//      Laplacian kernel against the grayscale image and report the
//      variance of the output. Low variance = uniform output = blurry
//      input. Thresholds are tuned to the synthetic fixture set and
//      will need re-tuning when real radiographs land (T3.7).
//
// The variance-of-Laplacian function is pure (takes width / height / a
// Uint8Array of grayscale pixels) so it can be unit-tested in node
// without DOM canvas. The Web Worker (qualityGate.worker.ts) wraps it
// with the off-main-thread decode step.

export const MIN_DIMENSION_PX = 256;
export const BLUR_REJECT_BELOW = 35; // variance below this is unusable.
export const BLUR_WARN_BELOW = 120; // borderline — surface a caveat.

export type Verdict = "pass" | "warn" | "reject";

export interface QualityResult {
  verdict: Verdict;
  reasons: string[];
  blur_score: number;
  min_dimension_px: number;
  width: number;
  height: number;
}

/**
 * Convert RGBA (Uint8ClampedArray) to a single-channel grayscale
 * Uint8Array using the BT.601 luma weights.
 */
export function rgbaToGray(rgba: Uint8ClampedArray | Uint8Array): Uint8Array {
  const out = new Uint8Array(rgba.length / 4);
  for (let i = 0, j = 0; i < rgba.length; i += 4, j += 1) {
    out[j] = Math.round(0.299 * rgba[i]! + 0.587 * rgba[i + 1]! + 0.114 * rgba[i + 2]!);
  }
  return out;
}

/**
 * Variance of a 3x3 Laplacian convolution of a grayscale image.
 * Mirrors `cv2.Laplacian(...).var()` from the original OpenCV recipe.
 *
 * Returns 0 for degenerate sizes (must be at least 3x3).
 */
export function varianceOfLaplacian(width: number, height: number, gray: Uint8Array): number {
  if (width < 3 || height < 3 || gray.length !== width * height) {
    return 0;
  }
  // 3x3 Laplacian: [[0, 1, 0], [1, -4, 1], [0, 1, 0]]
  const innerW = width - 2;
  const innerH = height - 2;
  const innerLen = innerW * innerH;
  const out = new Float64Array(innerLen);
  let mean = 0;
  for (let y = 1; y < height - 1; y += 1) {
    for (let x = 1; x < width - 1; x += 1) {
      const c = gray[y * width + x]!;
      const t = gray[(y - 1) * width + x]!;
      const b = gray[(y + 1) * width + x]!;
      const l = gray[y * width + x - 1]!;
      const r = gray[y * width + x + 1]!;
      const v = t + b + l + r - 4 * c;
      out[(y - 1) * innerW + (x - 1)] = v;
      mean += v;
    }
  }
  mean /= innerLen;
  let sumSq = 0;
  for (let i = 0; i < innerLen; i += 1) {
    const d = out[i]! - mean;
    sumSq += d * d;
  }
  return sumSq / innerLen;
}

/**
 * Apply the dimension + blur rules and return a structured result.
 * Pure — takes pixel data, returns a verdict.
 */
export function analyseGray(width: number, height: number, gray: Uint8Array): QualityResult {
  const reasons: string[] = [];
  let verdict: Verdict = "pass";

  const minDim = Math.min(width, height);
  if (minDim < MIN_DIMENSION_PX) {
    verdict = "reject";
    reasons.push(`Image is too small (${minDim}px); minimum is ${MIN_DIMENSION_PX}px.`);
  }

  const blur = varianceOfLaplacian(width, height, gray);
  if (blur < BLUR_REJECT_BELOW) {
    verdict = "reject";
    reasons.push(`Image is too blurry (variance ${blur.toFixed(1)}).`);
  } else if (verdict !== "reject" && blur < BLUR_WARN_BELOW) {
    verdict = "warn";
    reasons.push(`Image is borderline blurry (variance ${blur.toFixed(1)}).`);
  }

  return {
    verdict,
    reasons,
    blur_score: Number(blur.toFixed(2)),
    min_dimension_px: minDim,
    width,
    height,
  };
}

// ----------------------------------------------------------------------
// Browser-side adapter — runs the gate off the main thread.
// ----------------------------------------------------------------------

export interface RunQualityGateOptions {
  // Override for tests where Worker isn't available; defaults to the
  // bundled worker.
  workerFactory?: () => Worker;
}

let workerSingleton: Worker | null = null;

function getWorker(factory?: () => Worker): Worker {
  if (factory) return factory();
  if (workerSingleton) return workerSingleton;
  // Vite resolves the `?worker` URL at build time.
  workerSingleton = new Worker(new URL("../workers/qualityGate.worker.ts", import.meta.url), {
    type: "module",
  });
  return workerSingleton;
}

/**
 * Spawn the worker (or reuse the singleton) and post the file. Resolves
 * with a `QualityResult` or rejects on worker error / unsupported
 * environment.
 */
export function runQualityGate(
  file: File,
  opts: RunQualityGateOptions = {},
): Promise<QualityResult> {
  return new Promise((resolve, reject) => {
    let worker: Worker;
    try {
      worker = getWorker(opts.workerFactory);
    } catch (e) {
      reject(e);
      return;
    }
    const onMessage = (e: MessageEvent<QualityResult | { error: string }>) => {
      worker.removeEventListener("message", onMessage);
      worker.removeEventListener("error", onError);
      if ("error" in e.data) {
        reject(new Error(e.data.error));
      } else {
        resolve(e.data);
      }
    };
    const onError = (e: ErrorEvent) => {
      worker.removeEventListener("message", onMessage);
      worker.removeEventListener("error", onError);
      reject(new Error(e.message));
    };
    worker.addEventListener("message", onMessage);
    worker.addEventListener("error", onError);
    worker.postMessage({ file });
  });
}
