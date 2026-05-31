import { useEffect, useState } from 'react';
import { loadDatasetIndex } from '../lib/dataset';
import type { DatasetIndexEntry } from '../lib/types';
import { useDataset } from '../lib/useDataset';

export function DatasetSwitcher() {
  const { path, setPath } = useDataset();
  const [entries, setEntries] = useState<DatasetIndexEntry[]>([]);

  useEffect(() => {
    let cancelled = false;
    loadDatasetIndex().then((list) => {
      if (!cancelled) setEntries(list);
    });
    return () => {
      cancelled = true;
    };
  }, []);

  // Ensure the active path is always selectable even if it came from ?dataset=
  const hasActive = entries.some((e) => e.path === path);
  const options = hasActive
    ? entries
    : [{ slug: path, name: path.split('/').pop() || path, path }, ...entries];

  return (
    <label className="flex items-center gap-2 text-sm">
      <span className="hidden text-slate-500 sm:inline">Dataset</span>
      <select
        aria-label="Select dataset"
        value={path}
        onChange={(e) => setPath(e.target.value)}
        className="rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-sm font-medium text-slate-700 shadow-sm transition hover:border-slate-400 focus:border-accent-500"
      >
        {options.map((e) => (
          <option key={e.path} value={e.path}>
            {e.name}
          </option>
        ))}
      </select>
    </label>
  );
}
