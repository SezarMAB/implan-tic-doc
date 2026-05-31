// Universal_v2 schema types. Tolerant of extra fields via index signatures.

export type ProductDomain =
  | 'implant'
  | 'restorative'
  | 'generic_restoration'
  | 'surgical'
  | 'kit'
  | 'digital'
  | 'regenerative'
  | 'accessory';

export interface Dimensions {
  diameter_mm: number | null;
  length_mm: number | null;
  available_diameters_mm: number[];
  available_lengths_mm: number[];
  [k: string]: unknown;
}

export interface Connection {
  platform: string | null;
  prosthetic_platform: string | null;
  connection_type: string | null;
  connection_family: string[] | null;
  [k: string]: unknown;
}

export interface MaterialSurface {
  material: string | null;
  surface_type: string | null;
  [k: string]: unknown;
}

export interface ImplantGeometry {
  implant_level: string | null;
  body_shape: string | null;
  [k: string]: unknown;
}

export interface IdentificationFeatures {
  xray_visible_features: string[];
  visual_features: string[];
  distinguishing_features: string[];
  similar_to: string[];
  not_to_confuse_with: string[];
}

export interface ProductImages {
  main: string | null;
  technical_drawing: string | null;
  catalog_crops: string[];
  [k: string]: unknown;
}

export interface Product {
  id: string;
  manufacturer: string;
  product_domain: ProductDomain;
  product_type: string;
  subcategory: string | null;
  brand: string | null;
  system: string | null;
  line: string | null;
  name: string;
  raw_name: string | null;
  variant: string | null;
  article_number: string | null;
  dimensions: Dimensions;
  connection: Connection;
  material_surface: MaterialSurface;
  implant_geometry: ImplantGeometry;
  identification_features: IdentificationFeatures;
  images: ProductImages;
  confidence: { images?: number; [k: string]: unknown };
  notes: string | null;
  [k: string]: unknown;
}

export interface Edge {
  id: string;
  source_product_id: string;
  source_product_type: string;
  relationship_type: string;
  target_product_id: string;
  target_product_type: string;
  compatibility_scope: { platform: string | null; [k: string]: unknown };
  directionality: string;
  inference_status: 'explicit' | 'inferred';
  confidence: number;
  notes: string | null;
  [k: string]: unknown;
}

export interface SourceDoc {
  document_title: string;
  year?: number;
  [k: string]: unknown;
}

export interface DatasetMeta {
  manufacturer: string;
  manufacturer_slug: string;
  sources: SourceDoc[];
}

export interface Dataset {
  /** public-relative base path, e.g. "datasets/neoss" */
  path: string;
  meta: DatasetMeta;
  products: Product[];
  byId: Map<string, Product>;
  edges: Edge[];
}

export interface DatasetIndexEntry {
  slug: string;
  name: string;
  path: string;
}
