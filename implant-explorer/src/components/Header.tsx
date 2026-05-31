import { Link } from 'react-router-dom';
import { useDataset } from '../lib/useDataset';
import { DatasetSwitcher } from './DatasetSwitcher';

export function Header() {
  const { dataset } = useDataset();
  const manufacturer = dataset?.meta.manufacturer ?? 'Implant Explorer';
  const title = dataset?.meta.sources?.[0]?.document_title ?? 'Implant catalogue explorer';

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur supports-[backdrop-filter]:bg-white/75">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
        <Link to="/" className="group flex min-w-0 items-center gap-3">
          <span className="flex h-9 w-9 flex-none items-center justify-center rounded-lg bg-accent-600 text-sm font-bold text-white shadow-sm">
            ID
          </span>
          <span className="min-w-0">
            <span className="block truncate text-base font-semibold leading-tight text-slate-900 group-hover:text-accent-700">
              {manufacturer}
            </span>
            <span className="block truncate text-xs leading-tight text-slate-500">{title}</span>
          </span>
        </Link>
        <DatasetSwitcher />
      </div>
    </header>
  );
}
