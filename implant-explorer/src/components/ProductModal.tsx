import { useEffect, useRef } from 'react';
import { resolveImage } from '../lib/dataset';
import type { RelatedProduct } from '../lib/dataset';
import { firstOf, humanize, numberList } from '../lib/format';
import type { Dataset, Product } from '../lib/types';
import { Badge, MonoChip, RelationshipBadge } from './Badges';
import { ProductImage } from './ProductImage';

function Row({ label, value }: { label: string; value?: string | null }) {
  if (!value) return null;
  return (
    <div className="flex justify-between gap-4 border-b border-slate-100 py-1.5 text-sm last:border-0">
      <dt className="text-slate-500">{label}</dt>
      <dd className="text-right font-medium text-slate-800">{value}</dd>
    </div>
  );
}

export function ProductModal({
  ds,
  related,
  onClose,
}: {
  ds: Dataset;
  related: RelatedProduct | null;
  onClose: () => void;
}) {
  const closeRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!related) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', onKey);
    closeRef.current?.focus();
    document.body.style.overflow = 'hidden';
    return () => {
      document.removeEventListener('keydown', onKey);
      document.body.style.overflow = '';
    };
  }, [related, onClose]);

  if (!related) return null;
  const product: Product = related.product;
  const img = resolveImage(ds, product.images.main);
  const diameters = numberList(product.dimensions.available_diameters_mm);
  const lengths = numberList(product.dimensions.available_lengths_mm);

  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-slate-900/50 p-0 backdrop-blur-sm sm:items-center sm:p-4"
      role="dialog"
      aria-modal="true"
      aria-label={product.name}
      onClick={onClose}
    >
      <div
        className="flex max-h-[92vh] w-full max-w-2xl flex-col overflow-hidden rounded-t-2xl bg-white shadow-2xl sm:rounded-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4 border-b border-slate-100 p-4">
          <div className="min-w-0">
            <h2 className="text-base font-semibold leading-snug text-slate-900">{product.name}</h2>
            <p className="mt-0.5 text-xs text-slate-500">{humanize(product.product_type)}</p>
          </div>
          <button
            ref={closeRef}
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="flex-none rounded-md p-1.5 text-slate-400 transition hover:bg-slate-100 hover:text-slate-700"
          >
            <svg viewBox="0 0 20 20" className="h-5 w-5" fill="currentColor" aria-hidden="true">
              <path d="M6.28 5.22a.75.75 0 0 0-1.06 1.06L8.94 10l-3.72 3.72a.75.75 0 1 0 1.06 1.06L10 11.06l3.72 3.72a.75.75 0 1 0 1.06-1.06L11.06 10l3.72-3.72a.75.75 0 0 0-1.06-1.06L10 8.94 6.28 5.22Z" />
            </svg>
          </button>
        </div>

        <div className="grid gap-4 overflow-y-auto p-4 sm:grid-cols-2">
          <ProductImage
            src={img}
            alt={product.name}
            fallbackLabel={product.product_type || product.name}
            className="aspect-square rounded-xl border border-slate-100"
          />
          <div>
            <div className="mb-3 flex flex-wrap items-center gap-1.5">
              <RelationshipBadge
                relationship={related.relationship_type}
                inferred={related.inference_status === 'inferred'}
              />
              {product.article_number && <MonoChip>{product.article_number}</MonoChip>}
            </div>
            <dl>
              <Row label="System" value={firstOf(product.system, product.line, product.brand)} />
              <Row label="Subcategory" value={humanize(product.subcategory ?? undefined) || null} />
              <Row label="Platform" value={firstOf(product.connection.platform, product.connection.prosthetic_platform)} />
              <Row label="Connection" value={product.connection.connection_type} />
              <Row label="Material" value={product.material_surface.material} />
              <Row label="Diameters (mm)" value={diameters || null} />
              <Row label="Lengths (mm)" value={lengths || null} />
              <Row
                label="Confidence"
                value={`${(related.confidence ?? 0).toFixed(2)} · ${related.inference_status}`}
              />
            </dl>
          </div>
        </div>

        {product.notes && (
          <div className="border-t border-slate-100 bg-slate-50 p-4 text-sm text-slate-600">
            <span className="font-medium text-slate-700">Notes: </span>
            {product.notes}
          </div>
        )}
        {related.inference_status === 'inferred' && (
          <div className="border-t border-amber-100 bg-amber-50 p-3 text-center text-xs text-amber-700">
            <Badge tone="amber">inferred</Badge>{' '}
            This relationship was inferred from platform matching — verify before clinical reference.
          </div>
        )}
      </div>
    </div>
  );
}
