// Tiny file-validation helpers used by the upload UI. Kept apart from
// the component so the rules are unit-testable in isolation.

export const ACCEPTED_MIME_TYPES = ["image/png", "image/jpeg"] as const;
export const MAX_BYTES = 8 * 1024 * 1024; // 8 MiB — matches backend.

export type AcceptedMime = (typeof ACCEPTED_MIME_TYPES)[number];

export interface FileRejection {
  reason: "wrong_mime" | "too_large" | "empty";
  message: string;
}

export function validateFile(file: File): FileRejection | null {
  if (file.size === 0) {
    return { reason: "empty", message: "Selected file is empty." };
  }
  if (file.size > MAX_BYTES) {
    return {
      reason: "too_large",
      message: `File exceeds the ${Math.floor(MAX_BYTES / (1024 * 1024))} MiB limit.`,
    };
  }
  const mime = (file.type || "").toLowerCase();
  if (!ACCEPTED_MIME_TYPES.includes(mime as AcceptedMime)) {
    return {
      reason: "wrong_mime",
      message: "Only PNG or JPEG images are accepted.",
    };
  }
  return null;
}
