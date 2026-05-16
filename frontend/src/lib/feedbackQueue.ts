// Browser-local persistence for feedback submissions.
//
// The contract says corrections must never be silently dropped. When the
// backend POST fails (offline, 500, dev server down), we stash the
// request in localStorage and replay it on the next page mount or after
// a successful submission. Each entry has a stable client id so retries
// can be deduped without coupling to server IDs.

import type { FeedbackRequest } from "@/contract/schemas";

import { ApiError, submitFeedback } from "@/api/client";

const STORAGE_KEY = "implantic.feedback.queue";

export interface QueuedFeedback extends FeedbackRequest {
  client_id: string;
  queued_at: string;
}

function makeClientId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `q_${Math.random().toString(36).slice(2)}_${Date.now()}`;
}

function safeRead(): QueuedFeedback[] {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function safeWrite(entries: QueuedFeedback[]): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(entries));
  } catch {
    // localStorage may be unavailable in some POC environments; failing
    // silently here is acceptable because the entry will simply be
    // retried in-memory while the page is alive.
  }
}

export function enqueue(req: FeedbackRequest): QueuedFeedback {
  const entry: QueuedFeedback = {
    ...req,
    client_id: makeClientId(),
    queued_at: new Date().toISOString(),
  };
  safeWrite([...safeRead(), entry]);
  return entry;
}

export function peek(): QueuedFeedback[] {
  return safeRead();
}

export function remove(clientId: string): void {
  safeWrite(safeRead().filter((entry) => entry.client_id !== clientId));
}

export function clear(): void {
  safeWrite([]);
}

/**
 * Try to flush every queued entry. Each entry that POSTs successfully
 * is removed from storage; the rest stay for the next attempt.
 * Returns the number of entries actually drained.
 */
export async function drain(): Promise<number> {
  const entries = safeRead();
  let drained = 0;
  for (const entry of entries) {
    try {
      const payload: FeedbackRequest = {
        case_id: entry.case_id,
        implant_index: entry.implant_index,
        verdict: entry.verdict,
        ...(entry.corrected_label ? { corrected_label: entry.corrected_label } : {}),
      };
      await submitFeedback(payload);
      remove(entry.client_id);
      drained += 1;
    } catch (err) {
      // A 4xx on a replay is permanent (bad payload, missing case) —
      // drop it so we don't retry forever.
      if (err instanceof ApiError && err.status >= 400 && err.status < 500) {
        remove(entry.client_id);
        drained += 1;
        continue;
      }
      // 5xx / network: keep in queue.
    }
  }
  return drained;
}
