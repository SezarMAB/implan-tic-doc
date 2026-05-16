interface Props {
  value: number; // 0..1
  label: string;
  rank: number; // 1-based for accessible labels.
}

function pct(v: number): string {
  return `${Math.max(0, Math.min(100, Math.round(v * 100)))}%`;
}

export function ConfidenceBar({ value, label, rank }: Props) {
  return (
    <div className="flex items-center gap-3" data-testid={`prediction-${rank}`}>
      <span className="w-6 text-right text-xs font-medium text-slate-500">#{rank}</span>
      <span className="flex-1 truncate text-sm font-medium text-slate-800">{label}</span>
      <span
        role="meter"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(value * 100)}
        aria-label={`Confidence for ${label}`}
        className="h-2 w-32 overflow-hidden rounded-full bg-slate-100"
      >
        <span className="block h-full bg-slate-700" style={{ width: pct(value) }} />
      </span>
      <span className="w-12 text-right font-mono text-xs text-slate-700">{pct(value)}</span>
    </div>
  );
}
