# Implant Explorer

A small, responsive React app for exploring a dental-implant catalogue dataset and the
compatibility relationships between implants and their restorative / surgical / digital /
biomaterial components.

It is **generic across manufacturers**: any folder that follows the `universal_v2` schema can be
dropped in and explored without code changes.

> **Research / reference data only — not for clinical use.** The dataset is auto-extracted from a
> manufacturer catalogue and contains inferred relationships that need clinical review.

## Stack

- **Vite + React + TypeScript**
- **Tailwind CSS** (v3)
- **React Router** for list ↔ detail navigation
- **No backend** — the app fetches static JSON + images from `public/datasets/<slug>/` at runtime.

## Running

```bash
npm install
npm run dev      # start the dev server (default http://localhost:5173)
npm run build    # type-check (tsc -b) + production build to dist/
npm run preview  # serve the production build locally
```

## How the generic loader works

All data logic lives in `src/lib/dataset.ts` and is schema-driven, not manufacturer-specific:

- `loadDataset(path)` fetches `${path}/sources.json`, `${path}/products.json` and
  `${path}/compatibility_edges.json`, and returns
  `{ path, meta, products, byId, edges }`. `byId` is a `Map<id, Product>` for O(1) lookups.
- `getImplants(ds)` returns every product whose `product_domain === "implant"`.
- `getCompatible(ds, implantId)` walks the compatibility graph: it collects **every** edge where the
  implant is either `source_product_id` or `target_product_id`, takes the *other* endpoint as a
  related product, **de-dupes by product id** (keeping the strongest edge — explicit beats inferred,
  then higher confidence), and groups results into clinical buckets:

  | Bucket                | Source `product_domain`              |
  | --------------------- | ------------------------------------ |
  | Crowns & Restorative  | `restorative`, `generic_restoration` |
  | Surgical Tools        | `surgical`, `kit`                    |
  | Digital Workflow      | `digital`                            |
  | Biomaterials          | `regenerative`                       |

  Within each bucket, items are sub-grouped by `product_type` for readability.

Image paths in the JSON are **relative** (e.g. `images/implants/.../main.png`). They are resolved
against the dataset path via `resolveImage(ds, rel)` →
`<BASE_URL>/datasets/<slug>/images/...`. When `images.main` is `null` (or a file 404s),
`ProductImage` renders a clean tinted placeholder with the product's initial.

The loader tolerates extra/unknown fields and dangling edges (edges pointing at ids not present in
`products.json` are silently skipped).

## Adding another company's dataset

The app reads the available datasets from `public/datasets/index.json` and also honours a
`?dataset=<path>` query param, so there are two ways to add one:

### Option A — register it in the dropdown

1. Copy the company's `universal_v2` folder into `public/datasets/<slug>/`. It must contain
   `sources.json`, `products.json`, `compatibility_edges.json` and an `images/` tree.
2. Add an entry to `public/datasets/index.json`:

   ```json
   {
     "datasets": [
       { "slug": "neoss", "name": "Neoss", "path": "datasets/neoss" },
       { "slug": "acme", "name": "Acme Dental", "path": "datasets/acme" }
     ]
   }
   ```

3. Pick it from the **dataset switcher** in the header.

### Option B — load any folder ad-hoc

Drop the folder under `public/datasets/<slug>/` and open:

```
/?dataset=datasets/<slug>
```

No `index.json` edit needed — the switcher will still show the active dataset.

## Project layout

```
public/datasets/
  index.json            # list of available datasets
  neoss/                # a universal_v2 dataset (JSON + images/)
src/
  lib/
    types.ts            # universal_v2 TypeScript types (tolerant of extras)
    dataset.ts          # generic loader + graph logic (loadDataset, getCompatible, …)
    format.ts           # humanize / number-list helpers
    useDataset.ts       # React context + hook for the active dataset
  components/           # Header, DatasetSwitcher, cards, modal, image, badges, states
  pages/
    ImplantList.tsx     # route "/"  — searchable, filterable card grid
    ImplantDetail.tsx   # route "/implant/:id" — hero + identification + compatible buckets
  App.tsx               # router + layout shell
  main.tsx              # BrowserRouter entry
```

## Accessibility & responsiveness

- Mobile-first; 1 → 2 → 3 → 4 column grids across breakpoints. Sticky header.
- Keyboard-focusable cards, `aria-label`s on controls, modal closes on `Esc`/backdrop, focus moves
  to the close button on open, and the dialog uses `role="dialog" aria-modal`.
- Distinct loading / error / empty states.
- Provenance is surfaced subtly: `inferred` relationships and low `confidence.images` get muted tags
  / tooltips so reviewers know what to check.
