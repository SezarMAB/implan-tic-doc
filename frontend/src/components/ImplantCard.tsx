import { useState } from "react";

import { ConfidenceBar } from "@/components/ConfidenceBar";
import { DecisionBadge } from "@/components/DecisionBadge";
import { FeedbackControl } from "@/components/FeedbackControl";
import { UnknownState } from "@/components/UnknownState";
import type { Implant } from "@/contract/schemas";

interface Props {
  implant: Implant;
  caseId: string;
}

function CropImage({ src, alt }: { src: string; alt: string }) {
  const [failed, setFailed] = useState(false);
  if (failed) {
    return (
      <div
        data-testid="crop-placeholder"
        className="flex h-32 w-32 items-center justify-center rounded border border-dashed border-slate-300 bg-slate-50 text-xs text-slate-500"
      >
        crop preview unavailable
      </div>
    );
  }
  return (
    <img
      src={src}
      alt={alt}
      onError={() => setFailed(true)}
      data-testid="crop-image"
      className="h-32 w-32 rounded border border-slate-200 object-cover"
    />
  );
}

export function ImplantCard({ implant, caseId }: Props) {
  const isUnknown = implant.decision === "unknown";
  // Contract guarantees exactly 3 predictions; assert for the type-checker.
  const top = implant.predictions[0]!;

  return (
    <article
      data-testid={`implant-${implant.index}`}
      className="space-y-3 rounded border border-slate-200 bg-white p-4"
    >
      <header className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-slate-900">Implant #{implant.index + 1}</h3>
        <DecisionBadge decision={implant.decision} />
      </header>

      <div className="flex gap-4">
        <CropImage src={implant.crop_url} alt={`crop ${implant.index + 1}`} />

        <div className="flex-1 space-y-3">
          {isUnknown ? (
            <UnknownState explanation={implant.explanation} />
          ) : (
            <>
              <div className="space-y-1">
                <p className="text-xs uppercase tracking-wide text-slate-500">Top match</p>
                <p className="text-base font-semibold text-slate-900">
                  {top.manufacturer} {top.system}
                </p>
                <p className="text-xs text-slate-500">Connection: {top.connection}</p>
              </div>

              <div className="space-y-1">
                <p className="text-xs uppercase tracking-wide text-slate-500">Top-3 ranked</p>
                <div className="space-y-1">
                  {implant.predictions.map((p, i) => (
                    <ConfidenceBar
                      key={`${implant.index}-${i}`}
                      label={`${p.manufacturer} ${p.system}`}
                      value={p.confidence}
                      rank={i + 1}
                    />
                  ))}
                </div>
              </div>

              <p className="text-sm text-slate-700" data-testid="explanation">
                {implant.explanation}
              </p>
            </>
          )}

          {!isUnknown && implant.catalog.look_alikes.length > 0 && (
            <div className="text-xs text-slate-700" data-testid="lookalikes">
              <span className="font-medium text-slate-500">Look-alikes:</span>{" "}
              {implant.catalog.look_alikes.join(", ")}
            </div>
          )}
          {!isUnknown && implant.catalog.component_refs.length > 0 && (
            <div className="text-xs text-slate-700" data-testid="component-refs">
              <span className="font-medium text-slate-500">Component refs:</span>{" "}
              {implant.catalog.component_refs.join(", ")}
            </div>
          )}
        </div>
      </div>

      <FeedbackControl caseId={caseId} implantIndex={implant.index} />
    </article>
  );
}
