import type {
  Dataset,
  DatasetIndexEntry,
  DatasetMeta,
  Edge,
  Product,
  ProductDomain,
} from './types';

const BASE = import.meta.env.BASE_URL || '/';

/** Join the app base URL with a public-relative path (no leading slash). */
function publicUrl(rel: string): string {
  return `${BASE.replace(/\/$/, '')}/${rel.replace(/^\//, '')}`;
}

async function fetchJson<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Failed to load ${url} (HTTP ${res.status})`);
  return (await res.json()) as T;
}

/** Resolve a product image path (relative in JSON) to a fetchable URL. */
export function resolveImage(ds: Pick<Dataset, 'path'>, rel: string | null | undefined): string | null {
  if (!rel) return null;
  return publicUrl(`${ds.path}/${rel}`);
}

/** Load the list of available datasets from public/datasets/index.json. */
export async function loadDatasetIndex(): Promise<DatasetIndexEntry[]> {
  try {
    const data = await fetchJson<{ datasets: DatasetIndexEntry[] }>(publicUrl('datasets/index.json'));
    return data.datasets ?? [];
  } catch {
    return [];
  }
}

/**
 * Generic loader. `path` is public-relative, e.g. "datasets/neoss".
 * Works for ANY folder following the universal_v2 schema.
 */
export async function loadDataset(path: string): Promise<Dataset> {
  const cleanPath = path.replace(/\/$/, '');
  const [sources, productsFile, edgesFile] = await Promise.all([
    fetchJson<DatasetMeta>(publicUrl(`${cleanPath}/sources.json`)),
    fetchJson<{ products: Product[] }>(publicUrl(`${cleanPath}/products.json`)),
    fetchJson<{ compatibility_edges: Edge[] }>(publicUrl(`${cleanPath}/compatibility_edges.json`)),
  ]);

  const products = productsFile.products ?? [];
  const edges = edgesFile.compatibility_edges ?? [];
  const byId = new Map(products.map((p) => [p.id, p]));

  return { path: cleanPath, meta: sources, products, byId, edges };
}

/** All implant products. */
export function getImplants(ds: Dataset): Product[] {
  return ds.products.filter((p) => p.product_domain === 'implant');
}

export interface RelatedProduct {
  product: Product;
  relationship_type: string;
  inference_status: 'explicit' | 'inferred';
  confidence: number;
}

export type BucketKey = 'restorative' | 'surgical' | 'digital' | 'biomaterials';

export interface Bucket {
  key: BucketKey;
  label: string;
  /** related products grouped by product_type for readability */
  groups: { product_type: string; items: RelatedProduct[] }[];
  count: number;
}

const DOMAIN_TO_BUCKET: Partial<Record<ProductDomain, BucketKey>> = {
  restorative: 'restorative',
  generic_restoration: 'restorative',
  surgical: 'surgical',
  kit: 'surgical',
  digital: 'digital',
  regenerative: 'biomaterials',
};

const BUCKET_LABELS: Record<BucketKey, string> = {
  restorative: 'Crowns & Restorative',
  surgical: 'Surgical Tools',
  digital: 'Digital Workflow',
  biomaterials: 'Biomaterials',
};

export const BUCKET_ORDER: BucketKey[] = ['restorative', 'surgical', 'digital', 'biomaterials'];

/** An edge is "stronger" if it is explicit, then by confidence. */
function edgeStrength(e: Edge): number {
  return (e.inference_status === 'explicit' ? 1000 : 0) + (e.confidence ?? 0);
}

/**
 * Collect every product related to `implantId` through a compatibility edge
 * (in either direction), de-duped by product id keeping the strongest edge,
 * then grouped into clinical buckets and sub-grouped by product_type.
 */
export function getCompatible(ds: Dataset, implantId: string): Bucket[] {
  const best = new Map<string, RelatedProduct>();

  for (const e of ds.edges) {
    let otherId: string | null = null;
    if (e.source_product_id === implantId) otherId = e.target_product_id;
    else if (e.target_product_id === implantId) otherId = e.source_product_id;
    if (!otherId || otherId === implantId) continue;

    const product = ds.byId.get(otherId);
    if (!product) continue; // tolerate dangling edges

    const candidate: RelatedProduct = {
      product,
      relationship_type: e.relationship_type,
      inference_status: e.inference_status,
      confidence: e.confidence,
    };

    const existing = best.get(otherId);
    if (!existing) {
      best.set(otherId, candidate);
    } else {
      const existingEdgeStrength =
        (existing.inference_status === 'explicit' ? 1000 : 0) + existing.confidence;
      if (edgeStrength(e) > existingEdgeStrength) best.set(otherId, candidate);
    }
  }

  // bucket -> product_type -> items
  const buckets = new Map<BucketKey, Map<string, RelatedProduct[]>>();
  for (const rel of best.values()) {
    const bk = DOMAIN_TO_BUCKET[rel.product.product_domain];
    if (!bk) continue; // accessory / implant-implant edges are skipped
    if (!buckets.has(bk)) buckets.set(bk, new Map());
    const typeMap = buckets.get(bk)!;
    const t = rel.product.product_type || 'other';
    if (!typeMap.has(t)) typeMap.set(t, []);
    typeMap.get(t)!.push(rel);
  }

  const result: Bucket[] = [];
  for (const key of BUCKET_ORDER) {
    const typeMap = buckets.get(key);
    if (!typeMap || typeMap.size === 0) continue;
    const groups = [...typeMap.entries()]
      .map(([product_type, items]) => ({
        product_type,
        items: items.sort((a, b) => a.product.name.localeCompare(b.product.name)),
      }))
      .sort((a, b) => a.product_type.localeCompare(b.product_type));
    const count = groups.reduce((n, g) => n + g.items.length, 0);
    result.push({ key, label: BUCKET_LABELS[key], groups, count });
  }
  return result;
}

/** A chosen implant size to filter compatible components by. */
export interface DimensionSelection {
  diameter: number | null;
  length: number | null;
  /** when true, exclude platform-wide (dimension-agnostic) items */
  onlySpecific: boolean;
}

function numbersFromText(s: string): number[] {
  const out: number[] = [];
  const re = /[Ø∅]\s?(\d+(?:\.\d+)?)/g;
  let m: RegExpExecArray | null;
  while ((m = re.exec(s))) out.push(parseFloat(m[1]));
  return out;
}

/** Every diameter (mm) a product is associated with: explicit fields + name. */
function diameterSet(p: Product): Set<number> {
  const s = new Set<number>();
  const d = p.dimensions ?? ({} as Product['dimensions']);
  if (typeof d.diameter_mm === 'number') s.add(d.diameter_mm);
  (d.available_diameters_mm ?? []).forEach((x) => typeof x === 'number' && s.add(x));
  const tp = (p as { tool_properties?: { effective_diameter_mm?: number | null } }).tool_properties;
  if (tp && typeof tp.effective_diameter_mm === 'number') s.add(tp.effective_diameter_mm);
  numbersFromText(`${p.name ?? ''} ${p.variant ?? ''}`).forEach((x) => s.add(x));
  return s;
}

function lengthSet(p: Product): Set<number> {
  const s = new Set<number>();
  const d = p.dimensions ?? ({} as Product['dimensions']);
  if (typeof d.length_mm === 'number') s.add(d.length_mm);
  (d.available_lengths_mm ?? []).forEach((x) => typeof x === 'number' && s.add(x));
  return s;
}

/**
 * Does a product match the selected implant size? An axis passes when no value
 * is selected, when the product carries that exact value, or — for items with no
 * size of their own (platform-wide) — unless `onlySpecific` is set.
 */
export function matchesDimension(p: Product, sel: DimensionSelection): boolean {
  const passAxis = (val: number | null, set: Set<number>): boolean => {
    if (val == null) return true;
    if (set.size === 0) return !sel.onlySpecific; // platform-wide item
    return set.has(val);
  };
  return passAxis(sel.diameter, diameterSet(p)) && passAxis(sel.length, lengthSet(p));
}

/** Filter buckets/groups by the selected dimension, recomputing counts. Empty buckets are dropped. */
export function filterBuckets(buckets: Bucket[], sel: DimensionSelection): Bucket[] {
  if (sel.diameter == null && sel.length == null) return buckets;
  return buckets
    .map((b) => {
      const groups = b.groups
        .map((g) => ({
          product_type: g.product_type,
          items: g.items.filter((r) => matchesDimension(r.product, sel)),
        }))
        .filter((g) => g.items.length > 0);
      return { ...b, groups, count: groups.reduce((n, g) => n + g.items.length, 0) };
    })
    .filter((b) => b.count > 0);
}

/** Workflow contexts a component is used in. Order = display order. */
export const USE_CONTEXTS = ['Clinical', 'Laboratory', 'Digital'] as const;
export type UseContext = (typeof USE_CONTEXTS)[number];

const LAB_RE = /laborator|\blab\b|analog|replica|burn[- ]?out|castable|gold cylinder|\bcast\b|\bmodel\b|dummy/i;

/** Classify a product into one or more workflow contexts (generic, keyword + domain based). */
export function productContexts(p: Product): UseContext[] {
  const name = `${p.name ?? ''} ${p.raw_name ?? ''} ${p.subcategory ?? ''}`;
  const dom = p.product_domain;
  const isLab = LAB_RE.test(name);
  const ctx = new Set<UseContext>();

  if (dom === 'digital') ctx.add('Digital');
  if (isLab) ctx.add('Laboratory');
  if (dom === 'surgical' || dom === 'kit' || dom === 'regenerative') ctx.add('Clinical');
  if ((dom === 'restorative' || dom === 'generic_restoration') && !isLab) ctx.add('Clinical');
  if (dom === 'digital' && !isLab) ctx.add('Clinical'); // scan bodies / scanpegs are chairside too
  if (ctx.size === 0) ctx.add('Clinical');
  return [...ctx];
}

/** Count of compatible items per context across the given buckets. */
export function contextCounts(buckets: Bucket[]): Record<string, number> {
  const counts: Record<string, number> = {};
  for (const b of buckets)
    for (const g of b.groups)
      for (const r of g.items)
        for (const c of productContexts(r.product)) counts[c] = (counts[c] ?? 0) + 1;
  return counts;
}

/** Keep only products whose contexts intersect the selected set. Empty selection = no filter. */
export function filterBucketsByContext(buckets: Bucket[], selected: string[]): Bucket[] {
  if (selected.length === 0) return buckets;
  const sel = new Set(selected);
  return buckets
    .map((b) => {
      const groups = b.groups
        .map((g) => ({
          product_type: g.product_type,
          items: g.items.filter((r) => productContexts(r.product).some((c) => sel.has(c))),
        }))
        .filter((g) => g.items.length > 0);
      return { ...b, groups, count: groups.reduce((n, g) => n + g.items.length, 0) };
    })
    .filter((b) => b.count > 0);
}

/** Distinct, sorted platform values across the given implants. */
export function getPlatforms(implants: Product[]): string[] {
  const set = new Set<string>();
  for (const p of implants) {
    const plat = p.connection.platform ?? p.connection.prosthetic_platform;
    if (plat) set.add(plat);
  }
  return [...set].sort();
}
