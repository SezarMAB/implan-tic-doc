/// <reference lib="WebWorker" />

// Off-main-thread quality gate.
//
// Receives `{ file: File }`, decodes via createImageBitmap, rasterises
// to an OffscreenCanvas, runs the pure analyseGray() rule, and posts
// the result back. All decode + convolution work stays on the worker
// thread; the main thread only owns the verdict object.

import { analyseGray, rgbaToGray, type QualityResult } from "@/lib/qualityGate";

declare const self: DedicatedWorkerGlobalScope;

self.onmessage = async (e: MessageEvent<{ file: File }>) => {
  try {
    const { file } = e.data;
    if (!(file instanceof Blob)) {
      throw new Error("payload.file is not a Blob");
    }
    const bitmap = await createImageBitmap(file);
    const canvas = new OffscreenCanvas(bitmap.width, bitmap.height);
    const ctx = canvas.getContext("2d");
    if (!ctx) {
      throw new Error("could not acquire 2d context on OffscreenCanvas");
    }
    ctx.drawImage(bitmap, 0, 0);
    const { data } = ctx.getImageData(0, 0, bitmap.width, bitmap.height);
    const gray = rgbaToGray(data);
    const result: QualityResult = analyseGray(bitmap.width, bitmap.height, gray);
    self.postMessage(result);
    bitmap.close?.();
  } catch (err) {
    self.postMessage({ error: err instanceof Error ? err.message : String(err) });
  }
};
