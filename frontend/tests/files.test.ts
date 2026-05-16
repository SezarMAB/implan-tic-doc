import { describe, expect, it } from "vitest";

import { MAX_BYTES, validateFile } from "@/lib/files";

function makeFile(name: string, type: string, size: number): File {
  const data = new Uint8Array(size);
  return new File([data], name, { type });
}

describe("validateFile", () => {
  it("accepts a small PNG", () => {
    expect(validateFile(makeFile("x.png", "image/png", 1024))).toBeNull();
  });

  it("accepts a small JPEG", () => {
    expect(validateFile(makeFile("x.jpg", "image/jpeg", 2048))).toBeNull();
  });

  it("rejects GIF MIME", () => {
    const r = validateFile(makeFile("x.gif", "image/gif", 1024));
    expect(r?.reason).toBe("wrong_mime");
  });

  it("rejects empty files", () => {
    const r = validateFile(makeFile("empty.png", "image/png", 0));
    expect(r?.reason).toBe("empty");
  });

  it("rejects files over the max byte size", () => {
    const r = validateFile(makeFile("big.png", "image/png", MAX_BYTES + 1));
    expect(r?.reason).toBe("too_large");
  });
});
