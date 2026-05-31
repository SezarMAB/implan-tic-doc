import { createContext, useContext } from 'react';
import type { Dataset } from './types';

export interface DatasetContextValue {
  dataset: Dataset | null;
  loading: boolean;
  error: string | null;
  /** currently active public-relative path, e.g. "datasets/neoss" */
  path: string;
  /** switch to another dataset path (updates ?dataset= query param) */
  setPath: (path: string) => void;
}

export const DatasetContext = createContext<DatasetContextValue | null>(null);

export function useDataset(): DatasetContextValue {
  const ctx = useContext(DatasetContext);
  if (!ctx) throw new Error('useDataset must be used within DatasetProvider');
  return ctx;
}
