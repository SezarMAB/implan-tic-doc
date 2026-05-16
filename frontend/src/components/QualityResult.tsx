import type { QualityResult } from "@/lib/qualityGate";

interface Props {
  result: QualityResult;
}

const COLOR: Record<QualityResult["verdict"], string> = {
  pass: "border-emerald-300 bg-emerald-50 text-emerald-900",
  warn: "border-amber-300 bg-amber-50 text-amber-900",
  reject: "border-red-300 bg-red-50 text-red-900",
};

const LABEL: Record<QualityResult["verdict"], string> = {
  pass: "Image quality passed local checks.",
  warn: "Borderline image quality.",
  reject: "Image rejected by local quality gate.",
};

export function QualityResultCard({ result }: Props) {
  return (
    <div
      role="status"
      data-testid="quality-card"
      data-verdict={result.verdict}
      className={`rounded border p-3 text-sm ${COLOR[result.verdict]}`}
    >
      <p className="font-medium">{LABEL[result.verdict]}</p>
      {result.reasons.length > 0 && (
        <ul className="mt-1 list-disc pl-5 text-xs">
          {result.reasons.map((r, i) => (
            <li key={i}>{r}</li>
          ))}
        </ul>
      )}
      <p className="mt-1 text-xs opacity-80">
        {result.width}x{result.height}px · blur score {result.blur_score}
      </p>
    </div>
  );
}
