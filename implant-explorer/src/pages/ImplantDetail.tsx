import { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  USE_CONTEXTS,
  contextCounts,
  filterBuckets,
  filterBucketsByContext,
  getCompatible,
  resolveImage,
} from '../lib/dataset';
import type { RelatedProduct } from '../lib/dataset';
import { MultiSelect } from '../components/MultiSelect';
import { firstOf, humanize, numberList } from '../lib/format';
import type { IdentificationFeatures, Product } from '../lib/types';
import { useDataset } from '../lib/useDataset';
import { Badge, PlatformBadge } from '../components/Badges';
import { ProductCard } from '../components/ProductCard';
import { ProductImage } from '../components/ProductImage';
import { ProductModal } from '../components/ProductModal';
import { EmptyState, ErrorState, LoadingState } from '../components/States';

function Spec({ label, value }: { label: string; value?: string | null }) {
  if (!value) return null;
  return (
    <div>
      <dt className="text-xs uppercase tracking-wide text-slate-400">{label}</dt>
      <dd className="text-sm font-medium text-slate-800">{value}</dd>
    </div>
  );
}

function FeatureList({
  title,
  items,
  tone = 'slate',
}: {
  title: string;
  items: string[];
  tone?: 'slate' | 'amber';
}) {
  if (!items || items.length === 0) return null;
  const dot = tone === 'amber' ? 'bg-amber-400' : 'bg-accent-400';
  return (
    <div>
      <h4 className="mb-1.5 text-xs font-semibold uppercase tracking-wide text-slate-500">{title}</h4>
      <ul className="space-y-1">
        {items.map((it, i) => (
          <li key={i} className="flex gap-2 text-sm text-slate-700">
            <span className={`mt-1.5 h-1.5 w-1.5 flex-none rounded-full ${dot}`} aria-hidden="true" />
            <span>{it}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function IdentificationPanel({ feats }: { feats: IdentificationFeatures }) {
  const hasAny =
    feats.xray_visible_features.length ||
    feats.visual_features.length ||
    feats.distinguishing_features.length ||
    feats.similar_to.length ||
    feats.not_to_confuse_with.length;
  if (!hasAny) return null;

  return (
    <section className="rounded-2xl border border-accent-200 bg-accent-50/40 p-5">
      <h2 className="mb-4 flex items-center gap-2 text-base font-semibold text-slate-900">
        <span className="flex h-6 w-6 items-center justify-center rounded-md bg-accent-600 text-xs font-bold text-white">
          ID
        </span>
        Identification features
      </h2>
      <div className="grid gap-5 sm:grid-cols-2">
        <FeatureList title="X-ray visible" items={feats.xray_visible_features} />
        <FeatureList title="Distinguishing" items={feats.distinguishing_features} />
        <FeatureList title="Visual" items={feats.visual_features} />
        <FeatureList title="Similar to" items={feats.similar_to} />
        {feats.not_to_confuse_with.length > 0 && (
          <div className="sm:col-span-2">
            <FeatureList title="Do not confuse with" items={feats.not_to_confuse_with} tone="amber" />
          </div>
        )}
      </div>
    </section>
  );
}

function DimChip({
  value,
  selected,
  onToggle,
}: {
  value: number;
  selected: boolean;
  onToggle: (v: number) => void;
}) {
  return (
    <button
      type="button"
      aria-pressed={selected}
      onClick={() => onToggle(value)}
      className={`rounded-full border px-2.5 py-0.5 text-xs font-medium transition ${
        selected
          ? 'border-accent-500 bg-accent-500 text-white shadow-sm'
          : 'border-slate-200 bg-slate-50 text-slate-600 hover:border-accent-300 hover:text-accent-700'
      }`}
    >
      {value}
    </button>
  );
}

function DimensionTable({
  implant,
  selDiameter,
  selLength,
  onDiameter,
  onLength,
}: {
  implant: Product;
  selDiameter: number | null;
  selLength: number | null;
  onDiameter: (v: number) => void;
  onLength: (v: number) => void;
}) {
  const ds = numberList(implant.dimensions.available_diameters_mm);
  const ls = numberList(implant.dimensions.available_lengths_mm);
  if (!ds && !ls) return null;
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5">
      <h2 className="mb-1 text-base font-semibold text-slate-900">Available dimensions</h2>
      <p className="mb-3 text-xs text-slate-400">
        Select a size to filter the compatible components below.
      </p>
      <dl className="grid grid-cols-2 gap-4">
        {ds && (
          <div>
            <dt className="text-xs uppercase tracking-wide text-slate-400">Diameters (mm)</dt>
            <dd className="mt-1 flex flex-wrap gap-1.5">
              {implant.dimensions.available_diameters_mm.map((d) => (
                <DimChip key={d} value={d} selected={selDiameter === d} onToggle={onDiameter} />
              ))}
            </dd>
          </div>
        )}
        {ls && (
          <div>
            <dt className="text-xs uppercase tracking-wide text-slate-400">Lengths (mm)</dt>
            <dd className="mt-1 flex flex-wrap gap-1.5">
              {implant.dimensions.available_lengths_mm.map((l) => (
                <DimChip key={l} value={l} selected={selLength === l} onToggle={onLength} />
              ))}
            </dd>
          </div>
        )}
      </dl>
    </section>
  );
}

export function ImplantDetail() {
  const { id } = useParams<{ id: string }>();
  const { dataset, loading, error } = useDataset();
  const [active, setActive] = useState<RelatedProduct | null>(null);
  const [tab, setTab] = useState<string | null>(null);
  const [dim, setDim] = useState<{ diameter: number | null; length: number | null }>({
    diameter: null,
    length: null,
  });
  const [onlySpecific, setOnlySpecific] = useState(false);
  const [contexts, setContexts] = useState<string[]>([]);

  // reset filters when navigating to a different implant
  useEffect(() => {
    setDim({ diameter: null, length: null });
    setOnlySpecific(false);
    setContexts([]);
  }, [id]);

  const implant = id && dataset ? dataset.byId.get(decodeURIComponent(id)) : undefined;
  const buckets = useMemo(
    () => (dataset && implant ? getCompatible(dataset, implant.id) : []),
    [dataset, implant],
  );
  const dimBuckets = useMemo(
    () => filterBuckets(buckets, { diameter: dim.diameter, length: dim.length, onlySpecific }),
    [buckets, dim.diameter, dim.length, onlySpecific],
  );
  const ctxCounts = useMemo(() => contextCounts(dimBuckets), [dimBuckets]);
  const ctxOptions = useMemo(
    () => USE_CONTEXTS.filter((c) => ctxCounts[c] > 0).map((c) => ({ value: c, count: ctxCounts[c] })),
    [ctxCounts],
  );
  const viewBuckets = useMemo(
    () => filterBucketsByContext(dimBuckets, contexts),
    [dimBuckets, contexts],
  );
  const filterActive = dim.diameter != null || dim.length != null || contexts.length > 0;
  const totalShown = viewBuckets.reduce((n, b) => n + b.count, 0);

  if (loading) return <LoadingState />;
  if (error) return <ErrorState message={error} />;
  if (!dataset) return null;

  if (!implant || implant.product_domain !== 'implant') {
    return (
      <div className="mx-auto max-w-3xl px-4 py-10 sm:px-6">
        <BackLink />
        <div className="mt-6">
          <EmptyState title="Implant not found">
            This id is not present in the current dataset.
          </EmptyState>
        </div>
      </div>
    );
  }

  const hero = resolveImage(dataset, implant.images.main);
  const drawing = resolveImage(dataset, implant.images.technical_drawing);
  const platform = implant.connection.platform ?? implant.connection.prosthetic_platform;

  const activeKey = tab && viewBuckets.some((b) => b.key === tab) ? tab : viewBuckets[0]?.key;
  const activeBucket = viewBuckets.find((b) => b.key === activeKey);
  const toggleDiameter = (v: number) =>
    setDim((d) => ({ ...d, diameter: d.diameter === v ? null : v }));
  const toggleLength = (v: number) => setDim((d) => ({ ...d, length: d.length === v ? null : v }));
  const clearFilter = () => {
    setDim({ diameter: null, length: null });
    setOnlySpecific(false);
    setContexts([]);
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
      <BackLink />

      {/* Hero */}
      <section className="mt-4 grid gap-6 lg:grid-cols-[minmax(0,360px)_1fr]">
        <div className="flex flex-col gap-3">
          <ProductImage
            src={hero}
            alt={implant.name}
            fallbackLabel={implant.name}
            className="aspect-[4/3] rounded-2xl border border-slate-200 bg-white"
          />
          {drawing && (
            <ProductImage
              src={drawing}
              alt={`${implant.name} technical drawing`}
              className="aspect-[4/3] w-32 rounded-xl border border-slate-200 bg-white"
            />
          )}
        </div>

        <div>
          <div className="mb-2 flex flex-wrap items-center gap-1.5">
            <PlatformBadge platform={platform} />
            {implant.connection.connection_type && (
              <Badge>{implant.connection.connection_type}</Badge>
            )}
            {implant.implant_geometry.implant_level && (
              <Badge>{humanize(implant.implant_geometry.implant_level)}</Badge>
            )}
          </div>
          <h1 className="text-2xl font-semibold leading-tight text-slate-900">{implant.name}</h1>
          {firstOf(implant.system, implant.line) && (
            <p className="mt-1 text-sm text-slate-500">
              {firstOf(implant.system, implant.line)}
            </p>
          )}

          <dl className="mt-5 grid grid-cols-2 gap-4 sm:grid-cols-3">
            <Spec label="Body shape" value={implant.implant_geometry.body_shape} />
            <Spec label="Level" value={humanize(implant.implant_geometry.implant_level ?? undefined) || null} />
            <Spec label="Connection" value={implant.connection.connection_type} />
            <Spec label="Material" value={implant.material_surface.material} />
            <Spec label="Surface" value={implant.material_surface.surface_type} />
            <Spec label="Platform" value={platform} />
          </dl>
        </div>
      </section>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <IdentificationPanel feats={implant.identification_features} />
        <DimensionTable
          implant={implant}
          selDiameter={dim.diameter}
          selLength={dim.length}
          onDiameter={toggleDiameter}
          onLength={toggleLength}
        />
      </div>

      {/* Compatible buckets */}
      <section className="mt-10">
        <div className="flex flex-wrap items-end justify-between gap-2">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">Compatible components</h2>
            <p className="mt-0.5 text-sm text-slate-500">
              Related products linked through the compatibility graph. Click any card for full details.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-sm">
            {ctxOptions.length > 1 && (
              <MultiSelect
                label="Use"
                options={ctxOptions}
                selected={contexts}
                onChange={setContexts}
              />
            )}
            {filterActive && (
              <>
                {dim.diameter != null && (
                  <span className="rounded-full bg-accent-100 px-2 py-0.5 text-xs font-medium text-accent-700">
                    Ø {dim.diameter} mm
                  </span>
                )}
                {dim.length != null && (
                  <span className="rounded-full bg-accent-100 px-2 py-0.5 text-xs font-medium text-accent-700">
                    L {dim.length} mm
                  </span>
                )}
                {(dim.diameter != null || dim.length != null) && (
                  <label className="flex items-center gap-1.5 text-xs text-slate-600">
                    <input
                      type="checkbox"
                      checked={onlySpecific}
                      onChange={(e) => setOnlySpecific(e.target.checked)}
                      className="h-3.5 w-3.5 rounded border-slate-300 text-accent-600 focus:ring-accent-400"
                    />
                    Only size-specific
                  </label>
                )}
                <button
                  type="button"
                  onClick={clearFilter}
                  className="rounded-full border border-slate-200 px-2.5 py-0.5 text-xs font-medium text-slate-600 transition hover:border-slate-300 hover:text-slate-900"
                >
                  Clear
                </button>
              </>
            )}
          </div>
        </div>
        {filterActive && (
          <p className="mt-2 text-xs text-slate-400">
            Showing {totalShown} of {buckets.reduce((n, b) => n + b.count, 0)} compatible components
            {contexts.length > 0 && ` · use: ${contexts.join(', ')}`}
            {(dim.diameter != null || dim.length != null) &&
              (onlySpecific ? ' · size-specific only' : ' · platform-wide items included')}
            .
          </p>
        )}

        {viewBuckets.length === 0 ? (
          <div className="mt-4">
            <EmptyState
              title={
                filterActive
                  ? 'No components match the selected size'
                  : 'No compatible components found for this implant'
              }
            >
              {filterActive ? 'Try clearing the size filter or unchecking “Only size-specific”.' : undefined}
            </EmptyState>
          </div>
        ) : (
          <>
            {/* Tab bar */}
            <div
              role="tablist"
              aria-label="Compatible component categories"
              className="mt-4 flex gap-1 overflow-x-auto border-b border-slate-200"
            >
              {viewBuckets.map((bucket) => {
                const selected = bucket.key === activeKey;
                return (
                  <button
                    key={bucket.key}
                    role="tab"
                    type="button"
                    aria-selected={selected}
                    onClick={() => setTab(bucket.key)}
                    className={`-mb-px flex flex-none items-center gap-2 whitespace-nowrap border-b-2 px-3 py-2.5 text-sm font-medium transition ${
                      selected
                        ? 'border-accent-500 text-accent-700'
                        : 'border-transparent text-slate-500 hover:text-slate-800'
                    }`}
                  >
                    {bucket.label}
                    <span
                      className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                        selected ? 'bg-accent-100 text-accent-700' : 'bg-slate-100 text-slate-500'
                      }`}
                    >
                      {bucket.count}
                    </span>
                  </button>
                );
              })}
            </div>

            {/* Active tab panel */}
            {activeBucket && (
              <div role="tabpanel" className="mt-5 space-y-5">
                {activeBucket.groups.map((group) => (
                  <div key={group.product_type}>
                    <h4 className="mb-2 text-xs font-medium uppercase tracking-wide text-slate-400">
                      {humanize(group.product_type)} ({group.items.length})
                    </h4>
                    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-5">
                      {group.items.map((rel) => (
                        <ProductCard
                          key={rel.product.id}
                          ds={dataset}
                          related={rel}
                          onOpen={setActive}
                        />
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </>
        )}
      </section>

      <ProductModal ds={dataset} related={active} onClose={() => setActive(null)} />
    </div>
  );
}

function BackLink() {
  return (
    <Link
      to="/"
      className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 transition hover:text-accent-700"
    >
      <svg viewBox="0 0 20 20" className="h-4 w-4" fill="currentColor" aria-hidden="true">
        <path
          fillRule="evenodd"
          d="M12.79 5.23a.75.75 0 0 1 0 1.06L9.06 10l3.73 3.71a.75.75 0 1 1-1.06 1.06l-4.25-4.24a.75.75 0 0 1 0-1.06l4.25-4.24a.75.75 0 0 1 1.06 0Z"
          clipRule="evenodd"
        />
      </svg>
      Back to implants
    </Link>
  );
}
