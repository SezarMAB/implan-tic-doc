import { useMemo, useState } from 'react';
import { getImplants, getPlatforms } from '../lib/dataset';
import { useDataset } from '../lib/useDataset';
import { EmptyState, ErrorState, LoadingState } from '../components/States';
import { ImplantCard } from '../components/ImplantCard';

export function ImplantList() {
  const { dataset, loading, error } = useDataset();
  const [query, setQuery] = useState('');
  const [platform, setPlatform] = useState('all');

  const implants = useMemo(() => (dataset ? getImplants(dataset) : []), [dataset]);
  const platforms = useMemo(() => getPlatforms(implants), [implants]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return implants.filter((p) => {
      const plat = p.connection.platform ?? p.connection.prosthetic_platform;
      if (platform !== 'all' && plat !== platform) return false;
      if (!q) return true;
      const hay = `${p.name} ${p.line ?? ''} ${p.system ?? ''}`.toLowerCase();
      return hay.includes(q);
    });
  }, [implants, query, platform]);

  if (loading) return <LoadingState />;
  if (error) return <ErrorState message={error} />;
  if (!dataset) return null;

  return (
    <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
      <div className="mb-5 flex flex-col gap-1">
        <h1 className="text-xl font-semibold text-slate-900">Implants</h1>
        <p className="text-sm text-slate-500">
          {implants.length} implant {implants.length === 1 ? 'system' : 'systems'} ·{' '}
          {dataset.products.length} catalogue items · {dataset.edges.length} compatibility links
        </p>
      </div>

      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center">
        <div className="relative flex-1">
          <svg
            viewBox="0 0 20 20"
            className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
            fill="currentColor"
            aria-hidden="true"
          >
            <path
              fillRule="evenodd"
              d="M9 3.5a5.5 5.5 0 1 0 3.43 9.81l3.38 3.38a.75.75 0 1 0 1.06-1.06l-3.38-3.38A5.5 5.5 0 0 0 9 3.5ZM5 9a4 4 0 1 1 8 0 4 4 0 0 1-8 0Z"
              clipRule="evenodd"
            />
          </svg>
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search by name, line or system…"
            aria-label="Search implants"
            className="w-full rounded-lg border border-slate-300 bg-white py-2 pl-9 pr-3 text-sm shadow-sm transition placeholder:text-slate-400 focus:border-accent-500"
          />
        </div>
        {platforms.length > 0 && (
          <label className="flex items-center gap-2 text-sm">
            <span className="text-slate-500">Platform</span>
            <select
              value={platform}
              onChange={(e) => setPlatform(e.target.value)}
              aria-label="Filter by platform"
              className="rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-sm font-medium text-slate-700 shadow-sm focus:border-accent-500"
            >
              <option value="all">All</option>
              {platforms.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </label>
        )}
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="No implants match your filters">
          Try clearing the search or selecting a different platform.
        </EmptyState>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {filtered.map((implant) => (
            <ImplantCard key={implant.id} ds={dataset} implant={implant} />
          ))}
        </div>
      )}
    </div>
  );
}
