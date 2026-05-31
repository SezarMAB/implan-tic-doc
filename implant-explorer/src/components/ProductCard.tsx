import { resolveImage } from '../lib/dataset';
import { humanize } from '../lib/format';
import type { Dataset } from '../lib/types';
import type { RelatedProduct } from '../lib/dataset';
import { MonoChip, RelationshipBadge } from './Badges';
import { ProductImage } from './ProductImage';

export function ProductCard({
  ds,
  related,
  onOpen,
}: {
  ds: Dataset;
  related: RelatedProduct;
  onOpen: (rel: RelatedProduct) => void;
}) {
  const { product } = related;
  const img = resolveImage(ds, product.images.main);
  const lowImageConfidence =
    typeof product.confidence.images === 'number' && product.confidence.images < 0.5;

  return (
    <button
      type="button"
      onClick={() => onOpen(related)}
      className="group flex flex-col overflow-hidden rounded-lg border border-slate-200 bg-white text-left shadow-sm transition hover:-translate-y-0.5 hover:border-accent-300 hover:shadow-md"
    >
      <ProductImage
        src={img}
        alt={product.name}
        fallbackLabel={product.product_type || product.name}
        className="aspect-square border-b border-slate-100"
      />
      <div className="flex flex-1 flex-col gap-2 p-3">
        <h4 className="line-clamp-2 text-xs font-semibold leading-snug text-slate-900 group-hover:text-accent-700">
          {product.name}
        </h4>
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-[11px] text-slate-500">{humanize(product.product_type)}</span>
          {product.article_number && <MonoChip title="Article number">{product.article_number}</MonoChip>}
        </div>
        <div className="mt-auto flex flex-wrap items-center gap-1.5 pt-1">
          <RelationshipBadge
            relationship={related.relationship_type}
            inferred={related.inference_status === 'inferred'}
          />
          {lowImageConfidence && (
            <span
              title={`Low image confidence (${product.confidence.images})`}
              className="text-[10px] text-amber-600"
            >
              image ?
            </span>
          )}
        </div>
      </div>
    </button>
  );
}
