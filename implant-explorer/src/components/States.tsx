import type { ReactNode } from 'react';

export function LoadingState({ label = 'Loading dataset…' }: { label?: string }) {
  return (
    <div
      role="status"
      aria-live="polite"
      className="flex flex-col items-center justify-center gap-3 py-24 text-slate-500"
    >
      <span className="h-8 w-8 animate-spin rounded-full border-2 border-slate-300 border-t-accent-600" />
      <span className="text-sm">{label}</span>
    </div>
  );
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div
      role="alert"
      className="mx-auto my-16 max-w-lg rounded-xl border border-red-200 bg-red-50 p-6 text-center"
    >
      <h2 className="text-base font-semibold text-red-800">Couldn’t load this dataset</h2>
      <p className="mt-2 break-words text-sm text-red-700">{message}</p>
      <p className="mt-3 text-xs text-red-600">
        Check that the dataset folder exists under <code>public/datasets/</code> and contains
        <code> sources.json</code>, <code>products.json</code> and{' '}
        <code>compatibility_edges.json</code>.
      </p>
    </div>
  );
}

export function EmptyState({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center">
      <h3 className="text-sm font-semibold text-slate-700">{title}</h3>
      {children && <p className="mt-1 text-sm text-slate-500">{children}</p>}
    </div>
  );
}
