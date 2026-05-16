import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { ApiError, getHealth } from "@/api/client";

export function HomePage() {
  const health = useQuery({
    queryKey: ["health"],
    queryFn: ({ signal }) => getHealth(signal),
  });

  return (
    <main className="mx-auto max-w-3xl space-y-6 p-6">
      <header>
        <h1 className="text-2xl font-bold">Implantic</h1>
        <p className="text-sm text-gray-600">Local POC — synthetic data only.</p>
      </header>

      <section className="rounded border border-gray-200 bg-white p-4">
        <h2 className="text-lg font-semibold">Backend status</h2>
        {health.isLoading && <p className="text-sm text-gray-500">Pinging /api/health…</p>}
        {health.isError && (
          <p className="text-sm text-red-700" role="alert" data-testid="health-error">
            Could not reach backend:{" "}
            {health.error instanceof ApiError ? health.error.message : String(health.error)}
          </p>
        )}
        {health.data && (
          <dl className="grid grid-cols-2 gap-1 text-sm" data-testid="health-ok">
            <dt className="text-gray-500">Status</dt>
            <dd className="font-mono">{health.data.status}</dd>
            <dt className="text-gray-500">Backend version</dt>
            <dd className="font-mono">{health.data.version}</dd>
            <dt className="text-gray-500">Inference source</dt>
            <dd className="font-mono">{health.data.model_versions.source}</dd>
            <dt className="text-gray-500">Detector</dt>
            <dd className="font-mono">{health.data.model_versions.detector}</dd>
            <dt className="text-gray-500">Classifier</dt>
            <dd className="font-mono">{health.data.model_versions.classifier}</dd>
          </dl>
        )}
      </section>

      <nav className="flex gap-3">
        <Link
          to="/upload"
          className="rounded bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800"
        >
          New analysis
        </Link>
        <Link
          to="/history"
          className="rounded border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >
          History
        </Link>
      </nav>
    </main>
  );
}
