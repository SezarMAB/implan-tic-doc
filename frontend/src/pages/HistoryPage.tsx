import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { ApiError, listCases } from "@/api/client";
import type { Decision } from "@/contract/schemas";

function formatTimestamp(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d
    .toISOString()
    .replace("T", " ")
    .replace(/\.\d+Z$/, "Z");
}

const DECISION_STYLE: Record<Decision, string> = {
  confident: "bg-emerald-100 text-emerald-900",
  review_required: "bg-amber-100 text-amber-900",
  unknown: "bg-slate-200 text-slate-900",
};

export function HistoryPage() {
  const { data, isLoading, isError, error } = useQuery({
    queryKey: ["cases"],
    queryFn: ({ signal }) => listCases({ limit: 50 }, signal),
  });

  return (
    <main className="mx-auto max-w-3xl space-y-4 p-6">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">History</h1>
          <p className="text-sm text-slate-600">POC build — single user, no login.</p>
        </div>
        <Link
          to="/upload"
          className="rounded bg-slate-900 px-3 py-1 text-sm font-medium text-white hover:bg-slate-800"
        >
          New analysis
        </Link>
      </header>

      {isLoading && (
        <p data-testid="history-loading" className="text-sm text-slate-500">
          Loading…
        </p>
      )}

      {isError && (
        <p data-testid="history-error" role="alert" className="text-sm text-red-700">
          {error instanceof ApiError ? error.message : String(error)}
        </p>
      )}

      {data && data.items.length === 0 && (
        <p data-testid="history-empty" className="text-sm text-slate-600">
          No cases yet. Upload a synthetic fixture from the home page.
        </p>
      )}

      {data && data.items.length > 0 && (
        <table data-testid="history-table" className="w-full text-left text-sm">
          <thead className="text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="border-b border-slate-200 py-2">When</th>
              <th className="border-b border-slate-200">Case</th>
              <th className="border-b border-slate-200">Quality</th>
              <th className="border-b border-slate-200">Implants</th>
              <th className="border-b border-slate-200">Top decision</th>
              <th className="border-b border-slate-200">Top match</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((c) => (
              <tr
                key={c.case_id}
                data-testid={`history-row-${c.case_id}`}
                className="border-b border-slate-100"
              >
                <td className="py-2 font-mono text-xs text-slate-700">
                  {formatTimestamp(c.created_at)}
                </td>
                <td>
                  <Link
                    to={`/result/${c.case_id}`}
                    className="font-mono text-xs text-slate-600 underline"
                    title={c.case_id}
                  >
                    {c.case_id.slice(0, 8)}…
                  </Link>
                </td>
                <td>{c.image_quality}</td>
                <td className="font-mono">{c.implant_count}</td>
                <td>
                  <span
                    className={`rounded px-1.5 py-0.5 text-xs font-medium ${DECISION_STYLE[c.top_decision]}`}
                  >
                    {c.top_decision.replace("_", " ")}
                  </span>
                </td>
                <td className="text-slate-700">{c.top_prediction_label}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </main>
  );
}
