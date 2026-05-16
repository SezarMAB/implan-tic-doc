import { useEffect, useState } from "react";

import { ApiError, submitFeedback } from "@/api/client";
import type { CorrectedLabel, FeedbackRequest } from "@/contract/schemas";
import { drain, enqueue } from "@/lib/feedbackQueue";

interface Props {
  caseId: string;
  implantIndex: number;
}

type Status =
  | { kind: "idle" }
  | { kind: "submitting"; verdict: FeedbackRequest["verdict"] }
  | { kind: "submitted"; verdict: FeedbackRequest["verdict"] }
  | { kind: "queued"; verdict: FeedbackRequest["verdict"]; reason: string };

export function FeedbackControl({ caseId, implantIndex }: Props) {
  const [status, setStatus] = useState<Status>({ kind: "idle" });
  const [showCorrectIt, setShowCorrectIt] = useState(false);
  const [manufacturer, setManufacturer] = useState("");
  const [system, setSystem] = useState("");
  const [note, setNote] = useState("");

  // Best-effort replay any queued submissions when the control mounts.
  useEffect(() => {
    void drain();
  }, []);

  const post = async (
    verdict: FeedbackRequest["verdict"],
    correctedLabel?: CorrectedLabel,
  ): Promise<void> => {
    const payload: FeedbackRequest = {
      case_id: caseId,
      implant_index: implantIndex,
      verdict,
      ...(correctedLabel ? { corrected_label: correctedLabel } : {}),
    };
    setStatus({ kind: "submitting", verdict });
    try {
      await submitFeedback(payload);
      setStatus({ kind: "submitted", verdict });
      // After a success the network is probably up — flush old queue too.
      void drain();
    } catch (err) {
      enqueue(payload);
      const reason =
        err instanceof ApiError
          ? `${err.code}: ${err.message}`
          : err instanceof Error
            ? err.message
            : String(err);
      setStatus({ kind: "queued", verdict, reason });
    }
  };

  const onCorrect = () => void post("correct");
  const onWrong = () => void post("wrong");
  const onCorrectItSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const trimmedM = manufacturer.trim();
    const trimmedS = system.trim();
    if (!trimmedM || !trimmedS) return;
    const corrected: CorrectedLabel = {
      manufacturer: trimmedM,
      system: trimmedS,
      ...(note.trim() ? { note: note.trim() } : {}),
    };
    void post("corrected", corrected);
    setShowCorrectIt(false);
    setManufacturer("");
    setSystem("");
    setNote("");
  };

  const busy = status.kind === "submitting";

  return (
    <div className="space-y-2" data-testid={`feedback-${implantIndex}`}>
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Feedback</p>
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          data-testid="feedback-correct"
          disabled={busy}
          onClick={onCorrect}
          className="rounded border border-emerald-300 bg-emerald-50 px-3 py-1 text-sm text-emerald-900 hover:bg-emerald-100 disabled:opacity-50"
        >
          Correct
        </button>
        <button
          type="button"
          data-testid="feedback-wrong"
          disabled={busy}
          onClick={onWrong}
          className="rounded border border-red-300 bg-red-50 px-3 py-1 text-sm text-red-900 hover:bg-red-100 disabled:opacity-50"
        >
          Wrong
        </button>
        <button
          type="button"
          data-testid="feedback-correct-it"
          disabled={busy}
          onClick={() => setShowCorrectIt((v) => !v)}
          className="rounded border border-slate-300 bg-white px-3 py-1 text-sm text-slate-800 hover:bg-slate-50 disabled:opacity-50"
        >
          Correct it…
        </button>
      </div>

      {showCorrectIt && (
        <form
          data-testid="correct-it-form"
          onSubmit={onCorrectItSubmit}
          className="space-y-2 rounded border border-slate-200 bg-slate-50 p-3"
        >
          <div className="grid grid-cols-2 gap-2">
            <label className="text-xs text-slate-700">
              Manufacturer
              <input
                data-testid="correct-it-manufacturer"
                value={manufacturer}
                onChange={(e) => setManufacturer(e.target.value)}
                className="mt-0.5 block w-full rounded border border-slate-300 px-2 py-1 text-sm"
                required
              />
            </label>
            <label className="text-xs text-slate-700">
              System
              <input
                data-testid="correct-it-system"
                value={system}
                onChange={(e) => setSystem(e.target.value)}
                className="mt-0.5 block w-full rounded border border-slate-300 px-2 py-1 text-sm"
                required
              />
            </label>
          </div>
          <label className="block text-xs text-slate-700">
            Note (optional)
            <textarea
              data-testid="correct-it-note"
              value={note}
              onChange={(e) => setNote(e.target.value)}
              maxLength={500}
              className="mt-0.5 block w-full rounded border border-slate-300 px-2 py-1 text-sm"
            />
          </label>
          <div className="flex gap-2">
            <button
              type="submit"
              data-testid="correct-it-submit"
              disabled={!manufacturer.trim() || !system.trim()}
              className="rounded bg-slate-900 px-3 py-1 text-sm text-white hover:bg-slate-800 disabled:opacity-50"
            >
              Submit correction
            </button>
            <button
              type="button"
              onClick={() => setShowCorrectIt(false)}
              className="rounded border border-slate-300 px-3 py-1 text-sm text-slate-700"
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      {status.kind === "submitted" && (
        <p data-testid="feedback-submitted" className="text-xs text-emerald-700">
          Submitted ({status.verdict}). Thanks.
        </p>
      )}
      {status.kind === "queued" && (
        <p data-testid="feedback-queued" className="text-xs text-amber-700">
          Saved locally and will retry. ({status.reason})
        </p>
      )}
    </div>
  );
}
