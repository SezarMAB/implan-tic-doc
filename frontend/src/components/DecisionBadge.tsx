import type { Decision } from "@/contract/schemas";

const STYLE: Record<Decision, { className: string; label: string }> = {
  confident: {
    className: "bg-emerald-100 text-emerald-900 border-emerald-300",
    label: "Confident",
  },
  review_required: {
    className: "bg-amber-100 text-amber-900 border-amber-300",
    label: "Review required",
  },
  unknown: {
    className: "bg-slate-200 text-slate-900 border-slate-400",
    label: "Unknown",
  },
};

export function DecisionBadge({ decision }: { decision: Decision }) {
  const s = STYLE[decision];
  return (
    <span
      data-testid={`decision-${decision}`}
      className={`inline-flex items-center rounded-full border px-2 py-0.5 text-xs font-medium ${s.className}`}
    >
      {s.label}
    </span>
  );
}
