# Neoss — Extraction Report

**Source:** `catalog-1.pdf` — *Neoss Product Catalogue UK 2025* (19 physical PDF pages = catalogue spreads, ≈ printed pp. 2–33).
**Schema:** Universal Dental Implant Brochure Extraction (products / implants / restorative / surgical / digital / compatibility_edges / compatibility_matrix).
**Run date:** 2026-05-31.

## Method
- Rendered all 19 pages to PNG at 150 dpi (`images/pages/`) + extracted the embedded text layer (clean, ~3.1k chars/page) with PyMuPDF.
- Four parallel domain extractors (implants / restorative / surgical / digital) read text + page images.
- **Mid-run correction:** the catalogue is laid out as 2-up spreads, so *printed* page N ≈ *physical* page N/2. The first digital/biomaterials pass read the wrong physical pages and found nothing; a second gap-fill pass on the correct physical pages (digital → p9, biomaterials → p15, restorative SKU grids → p11–13, surgical drills/guide → p6/p8) recovered the missing mass.
- Deterministic merge built cross-domain compatibility edges from platform tags and wrote the matrix.

## Counts
| Domain | Records |
|---|---|
| Implants | 6 |
| Restorative components (incl. 5 generic restoration types) | 187 |
| Surgical tools + kits | 154 |
| Digital components | 21 |
| Biomaterials (regenerative) | 13 |
| Support / accessory (torque & speed reference) | 1 |
| **Total products** | **382** |
| With article number / REF | 358 |
| Compatibility edges | 1167 |
| Compatibility groups (platforms) | 4 (SP, NP, Multi-Unit, Access) |
| Products with linked image (`images.main`) | 363 / 382 (95%) |
| Image files on disk | 412 (per-product crops + 19 page snapshots) |
| Validation errors / warnings | 0 / 0 |

## Images
Per-product figures were cropped from the catalogue and written to `images/{implants|prosthetics|tools|digital|biomaterials}/{id}/main.png`, matching the zimvie folder layout. Size/platform variants of a product type share that type's figure. Two extraction methods were used and every crop was verified non-blank (ink-coverage check ≥ 2%): (a) vision-located bounding boxes cropped from 300-dpi page renders, and (b) for the dense surgical/digital spreads where free-form boxes hit whitespace, the actual embedded raster images were extracted from the PDF and matched via numbered overlays. The 19 unimaged records are genuinely figure-less rows in the catalogue (text-only): the torque/speed reference, the CAD/CAM library, the generic Surgical Instrument Kit row, 5 X-ray Planner rows, SmartPeg text entries, LOCATOR torque-wrench/driver text rows. Every linked path is verified to exist on disk and to be non-blank; the 19 full-page snapshots remain under `images/pages/` as primary traceability.

## Implant systems covered
Single family **Neoss ProActive®**, CP Titanium grade 4, ProActive surface (blasted, fluoride-modified, hydrophilic):
- **ProActive Edge** (SP) — Ø3.5/4.0/4.5/5.0
- **ProActive Tapered** (SP) — Ø3.5/4.0/4.5/5.0/5.5
- **ProActive Wide** (SP) — Ø6.0
- **ProActive Sinus** (SP) — Ø6.5
- **ProActive Straight** (SP) — Ø3.5/4.0/4.5/5.0/5.5
- **ProActive Straight NP Ø3.25** (NP)

## Connection / platform findings
- **One internal conical connection** shared across the whole range — the strongest single identification hallmark for Neoss.
- **Two implant platforms:** SP (Standard) for Ø3.5–6.5, NP (Narrow) only for Ø3.25.
- **Four prosthetic platform families** in the restorative/ARC line: Neoss SP, Neoss NP, Neoss Access, Neoss Multi-Unit; each restoration available in Straight (SSC) and Angulated (ASC) screw-channel.

## Compatibility model
- Implant↔component edges are **platform-derived (inferred, conf 0.5–0.7)** and flagged for manual review — the catalogue states the single-connection principle but does not enumerate every variant pair.
- Line-specific surgical kits (Straight/Tapered/Edge, incl. NP) are linked to their implant line as **explicit** `drilled_with` (conf 0.85).
- Crowns/restorations are represented through **generic restoration products** linked via `supports` edges (ti-base → screw-retained crown, abutment → cement-retained crown, MUA → full-arch/bridge, attachment → overdenture). No direct crown→implant edges, per spec.

## Needs manual review
1. **Image crops are auto-located** — bounding boxes were placed by vision over page renders; most are clean but some (near-white components, tiny screw/LOCATOR figures) are approximate (±0.02) and a few size-variants share a type figure. Spot-check the crops where `confidence.images < 0.6`. 8 figure-less records remain null (see Images).
2. **Platform-inferred compatibility edges** (the bulk of 1167) need clinician confirmation; Access/Multi-Unit components are linked to SP implants through the abutment chain at conf 0.5.
3. **`body_shape` for Edge/Wide/Sinus** inferred from silhouette (tip < flange), lower confidence; Straight/Tapered explicit from line names.
4. **ProActive surface wording** taken from standard Neoss description; the exact marketing sentence was not in the page text layer — verify if exactness matters.
5. **LOCATOR / Equator** overdenture tools are Zest-brand components distributed in the Neoss catalogue (noted in record `notes`).
6. **Straight twist-drill lengths** stored as range endpoints `[7,17]`, not the full enumerated step list.
7. Catalogue references printed pages up to 33 but the PDF holds 19 physical spreads — coverage is the full PDF; any content only on absent printed pages is out of scope.
