// Typed fetch client. Every response goes through a zod schema so the
// frontend never trusts a payload that drifted from the contract.

import {
  AnalyzeResponse,
  CaseListResponse,
  ErrorBody,
  FeedbackResponse,
  HealthResponse,
} from "@/contract/schemas";
import type { FeedbackRequest } from "@/contract/schemas";

export class ApiError extends Error {
  status: number;
  code: string;
  details: Record<string, unknown> | undefined;

  constructor(
    status: number,
    body: { error: string; message: string; details?: Record<string, unknown> | undefined },
  ) {
    super(body.message);
    this.status = status;
    this.code = body.error;
    this.details = body.details;
    this.name = "ApiError";
  }
}

const BASE = "/api";

async function parseError(res: Response): Promise<never> {
  let payload: unknown;
  try {
    payload = await res.json();
  } catch {
    payload = { error: "non_json", message: res.statusText };
  }
  const parsed = ErrorBody.safeParse(payload);
  if (parsed.success) {
    throw new ApiError(res.status, parsed.data);
  }
  throw new ApiError(res.status, {
    error: "unknown",
    message: typeof payload === "object" ? JSON.stringify(payload) : String(payload),
  });
}

function init(signal: AbortSignal | undefined, extra: RequestInit = {}): RequestInit {
  return signal ? { ...extra, signal } : extra;
}

export async function getHealth(signal?: AbortSignal): Promise<HealthResponse> {
  const res = await fetch(`${BASE}/health`, init(signal));
  if (!res.ok) await parseError(res);
  return HealthResponse.parse(await res.json());
}

export async function analyze(file: Blob, signal?: AbortSignal): Promise<AnalyzeResponse> {
  const fd = new FormData();
  fd.append("image", file);
  const res = await fetch(`${BASE}/analyze`, init(signal, { method: "POST", body: fd }));
  if (!res.ok) await parseError(res);
  return AnalyzeResponse.parse(await res.json());
}

export async function submitFeedback(
  body: FeedbackRequest,
  signal?: AbortSignal,
): Promise<FeedbackResponse> {
  const res = await fetch(
    `${BASE}/feedback`,
    init(signal, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }),
  );
  if (!res.ok) await parseError(res);
  return FeedbackResponse.parse(await res.json());
}

export async function listCases(
  params: { limit?: number; cursor?: string } = {},
  signal?: AbortSignal,
): Promise<CaseListResponse> {
  const qs = new URLSearchParams();
  if (params.limit !== undefined) qs.set("limit", String(params.limit));
  if (params.cursor) qs.set("cursor", params.cursor);
  const url = qs.toString() ? `${BASE}/cases?${qs}` : `${BASE}/cases`;
  const res = await fetch(url, init(signal));
  if (!res.ok) await parseError(res);
  return CaseListResponse.parse(await res.json());
}
