import { useEffect } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { ImplantCard } from "@/components/ImplantCard";
import type { AnalyzeResponse } from "@/contract/schemas";
import { queryClient } from "@/queryClient";

export function ResultPage() {
  const { caseId } = useParams<{ caseId: string }>();
  const navigate = useNavigate();
  const data = caseId ? queryClient.getQueryData<AnalyzeResponse>(["case", caseId]) : undefined;

  useEffect(() => {
    if (!data) {
      navigate("/upload", { replace: true });
    }
  }, [data, navigate]);

  if (!data) {
    return (
      <main className="mx-auto max-w-3xl p-6">
        <p data-testid="result-missing" className="text-sm text-slate-600">
          No result in memory — redirecting to upload…
        </p>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-3xl space-y-4 p-6">
      <header className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold">Analysis result</h1>
          <p className="text-xs text-slate-500" data-testid="case-meta">
            Case {data.case_id} · {data.implants.length} implant
            {data.implants.length === 1 ? "" : "s"} · quality {data.image_quality} · model{" "}
            {data.model_versions.source}/{data.model_versions.detector}+
            {data.model_versions.classifier}
          </p>
        </div>
        <Link
          to="/upload"
          className="rounded border border-slate-300 px-3 py-1 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >
          New analysis
        </Link>
      </header>

      {data.status === "no_implants_detected" && (
        <div
          role="status"
          data-testid="no-implants"
          className="rounded border border-slate-300 bg-slate-50 p-4 text-sm text-slate-700"
        >
          No implant was detected in the uploaded image. Try a tighter crop centred on the
          radiopaque fixture.
        </div>
      )}

      <section className="space-y-3" data-testid="implants">
        {data.implants.map((implant) => (
          <ImplantCard key={implant.index} implant={implant} caseId={data.case_id} />
        ))}
      </section>
    </main>
  );
}
