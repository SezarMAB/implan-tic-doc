import type { ReactNode } from 'react';
import { humanize } from '../lib/format';

export function Badge({
  children,
  tone = 'slate',
  title,
}: {
  children: ReactNode;
  tone?: 'slate' | 'accent' | 'amber' | 'green';
  title?: string;
}) {
  const tones: Record<string, string> = {
    slate: 'bg-slate-100 text-slate-600 ring-slate-200',
    accent: 'bg-accent-50 text-accent-700 ring-accent-200',
    amber: 'bg-amber-50 text-amber-700 ring-amber-200',
    green: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  };
  return (
    <span
      title={title}
      className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${tones[tone]}`}
    >
      {children}
    </span>
  );
}

/** Monospace chip for article numbers / codes. */
export function MonoChip({ children, title }: { children: ReactNode; title?: string }) {
  return (
    <span
      title={title}
      className="inline-flex items-center rounded bg-slate-900/5 px-1.5 py-0.5 font-mono text-[11px] text-slate-600 ring-1 ring-inset ring-slate-900/10"
    >
      {children}
    </span>
  );
}

export function PlatformBadge({ platform }: { platform: string | null | undefined }) {
  if (!platform) return null;
  return <Badge tone="accent" title="Prosthetic platform">{platform}</Badge>;
}

/** Relationship badge with an optional muted "inferred" tag. */
export function RelationshipBadge({
  relationship,
  inferred,
}: {
  relationship: string;
  inferred?: boolean;
}) {
  return (
    <span className="inline-flex items-center gap-1">
      <Badge tone="accent">{humanize(relationship)}</Badge>
      {inferred && (
        <Badge tone="amber" title="Inferred relationship — needs clinical review">
          inferred
        </Badge>
      )}
    </span>
  );
}
