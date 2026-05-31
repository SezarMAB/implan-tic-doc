import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';
import { useSearchParams } from 'react-router-dom';
import { loadDataset } from '../lib/dataset';
import type { Dataset } from '../lib/types';
import { DatasetContext } from '../lib/useDataset';

const DEFAULT_PATH = 'datasets/neoss';

export function DatasetProvider({ children }: { children: ReactNode }) {
  const [searchParams, setSearchParams] = useSearchParams();
  const path = searchParams.get('dataset') || DEFAULT_PATH;

  const [dataset, setDataset] = useState<Dataset | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    loadDataset(path)
      .then((ds) => {
        if (!cancelled) setDataset(ds);
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setDataset(null);
          setError(err instanceof Error ? err.message : 'Failed to load dataset');
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [path]);

  const setPath = useCallback(
    (next: string) => {
      const params = new URLSearchParams(searchParams);
      if (next === DEFAULT_PATH) params.delete('dataset');
      else params.set('dataset', next);
      setSearchParams(params);
    },
    [searchParams, setSearchParams],
  );

  const value = useMemo(
    () => ({ dataset, loading, error, path, setPath }),
    [dataset, loading, error, path, setPath],
  );

  return <DatasetContext.Provider value={value}>{children}</DatasetContext.Provider>;
}
