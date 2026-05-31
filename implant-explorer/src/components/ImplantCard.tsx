import { Link } from 'react-router-dom';
import { resolveImage } from '../lib/dataset';
import { firstOf, numberList } from '../lib/format';
import type { Dataset, Product } from '../lib/types';
import { Badge, PlatformBadge } from './Badges';
import { ProductImage } from './ProductImage';

export function ImplantCard({ ds, implant }: { ds: Dataset; implant: Product }) {
  const img = resolveImage(ds, implant.images.main);
  const subtitle = firstOf(implant.line, implant.system, implant.product_type);
  const diameters = numberList(implant.dimensions.available_diameters_mm);
  const lengths = numberList(implant.dimensions.available_lengths_mm);
  const platform = implant.connection.platform ?? implant.connection.prosthetic_platform;

  return (
    <Link
      to={`/implant/${encodeURIComponent(implant.id)}`}
      className="group flex flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm transition hover:-translate-y-0.5 hover:border-accent-300 hover:shadow-md focus-visible:-translate-y-0.5"
    >
      <ProductImage
        src={img}
        alt={implant.name}
        fallbackLabel={implant.name}
        className="aspect-[4/3] border-b border-slate-100"
      />
      <div className="flex flex-1 flex-col gap-3 p-4">
        <div>
          <h3 className="line-clamp-2 text-sm font-semibold leading-snug text-slate-900 group-hover:text-accent-700">
            {implant.name}
          </h3>
          {subtitle && <p className="mt-0.5 text-xs text-slate-500">{subtitle}</p>}
        </div>
        <div className="flex flex-wrap gap-1.5">
          <PlatformBadge platform={platform} />
          {implant.implant_geometry.body_shape && (
            <Badge>{implant.implant_geometry.body_shape}</Badge>
          )}
        </div>
        <dl className="mt-auto space-y-1 text-xs text-slate-500">
          {diameters && (
            <div className="flex gap-1">
              <dt className="font-medium text-slate-600">Ø</dt>
              <dd className="truncate">{diameters} mm</dd>
            </div>
          )}
          {lengths && (
            <div className="flex gap-1">
              <dt className="font-medium text-slate-600">L</dt>
              <dd className="truncate">{lengths} mm</dd>
            </div>
          )}
        </dl>
      </div>
    </Link>
  );
}
