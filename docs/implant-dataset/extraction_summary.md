# Dental Implant Brochure Extraction — Summary

**Run:** 2026-05-21 · **Mode:** pilot (3 of 50 PDF-bearing companies) · **Images:** full vision crop.
**Input:** `../implant-catalogs/` · **Output:** `./implant-dataset/`

## Final report

```text
Processed manufacturers: 3
Processed source files:   12
Extracted implants:       19
Extracted prosthetic components: 39
Extracted compatibility rules:   14 (evidence-backed)
Images extracted:         69 (page renders + implant/prosthetic crops)
Warnings:                 0
Errors:                   0
```

## Validation (tools/validate.py)

- All 12 JSON files parse.
- 0 missing image paths (every linked PNG exists on disk).
- 0 duplicate IDs.
- 0 non-numeric mm values.
- Every implant carries `source_references` (source_id + page).

## Per-manufacturer

### Neodent — `neodent/`
- 1 source: Neodent GM Product Catalogue (EN). Text layer strong, no OCR needed.
- 5 implant systems (Grand Morse line): Helix GM, Drive GM, Titamax GM, Helix GM Narrow (NGM), Helix Short (HS).
- 13 prosthetic components; 4 compatibility rules.
- Key rule captured: single GM prosthetic platform across all standard GM diameters (platform switching, 16° Morse taper + internal index). NGM and HS are **separate, non-cross-compatible** platforms.

### ZimVie (Zimmer Biomet / Biomet 3i) — `zimvie/`
- 10 sources: 3 true product catalogs/ordering brochures (T3 PRO Certain, TSX, External Hex ordering) + 7 clinical compendiums/white papers (registered, no orderable tables).
- 13 implant records: TSX (6 diameter variants), Certain internal connection (T3 PRO / T3 / Full Osseotite / PREVAIL, 4 records), External Hex T3 (3 records).
- 14 prosthetic components; 6 compatibility rules (Certain vs External Hex platform diameters).

### JDentalCare — `jdentalcare/`
- 1 source: JDEvolution Product Catalogue (8 pages, all rendered at 200 dpi + viewed).
- 1 implant record: JDEvolution (bone-level tapered, conical + internal-hex, built-in platform switching, anatomic collar, apical cutting blades). Ø3.7/4.3/5.0/6.0 × L6–18, Machined + SLA surfaces.
- 12 prosthetic components; 4 compatibility rules. Single 3.4 mm abutment interface across all four diameters (one shared connection — confirmed from p2 dimension table).
- 5 product crops, all re-viewed/re-cropped clean.

## Needs manual review

**Neodent**
1. Variants stored as size-matrix arrays — expand to per-SKU objects from article grids (pp.47/49/51/133/151) if SKU-level granularity is required.
2. NGM (pp.134–139) and HS (pp.152–157) full component sets + article numbers not transcribed (only Ti-base modelled).
3. Dimensioned "Measurements GM" technical drawings (pp.66–67) not cropped.
4. Out-of-scope systems present but not extracted: Zi Ceramic, Zygoma GM, NeoArch, NeoConvert.
5. `implant-catalogs/neodent/source.md` is stale — it records a 403 failure, but a valid 26 MB `catalog.pdf` exists and was used.

**ZimVie**
1. Certain restorative SKUs (catalog-8 pp.29–32) — text layer unreliable; recorded with section evidence only.
2. T3 Short external-hex per-cell article numbers truncated.
3. External Hex implants have no isolated product photo (main image null; table-header crop kept as evidence).
4. Thread pitch/profile left null (not stated in catalogs).
5. TSV and Trabecular Metal: compendiums only, no product catalog → no dimensions extracted.

**JDentalCare**
1. JDEvolution Plus short implants (L6/L8, codes JDDICS4D/EVDICS6) referenced only in p3 margins — no full specs in this catalogue.
2. Titanium grade, thread pitch/depth, per-record platform diameter (mm), publication year not printed → `null`.
3. Ø5.0/Ø6.0 dual tip-diameter values transcribed from a low-res table image — verify if precision-critical.
4. JD Icon and other JDentalCare lines not present in this JDEvolution-only catalogue.
5. Modelled as one matrix record (Neodent style); explode to per-SKU objects from the p4–8 ordering lists if SKU-level granularity is needed.

## To extend to the full corpus

Re-run the same per-manufacturer subagent pattern on the remaining 48 PDF-bearing companies in `../implant-catalogs/` (folders with `catalog*.pdf`), then re-run `tools/validate.py` and regenerate this file + `global_index.json`. Heavy-PDF brands (camlog, dentium, thommen, kyocera, mci, sds, southern, mode-medikal — each ~8–10 PDFs) should get their own subagent each; single-PDF brands can be batched.

---

## Neoss (universal_v2 schema) — added 2026-05-31

### Neoss — `neoss/`
- 1 source: *Neoss Product Catalogue UK 2025* (`catalog-1.pdf`, 19 physical spreads ≈ printed pp.2–33), full text layer + 19 page PNGs at 150 dpi.
- **382 products**: 6 implants, 187 restorative (incl. 5 generic restoration types), 154 surgical tools/kits, 21 digital, 13 biomaterials, 1 torque/speed reference. **358** carry article numbers.
- **1167 compatibility edges**, **4 platform groups** (SP / NP / Multi-Unit / Access). Single internal conical connection is the Neoss identification hallmark.
- Implant family Neoss ProActive: Edge, Tapered, Wide, Sinus, Straight (SP) + Straight NP Ø3.25 (NP). CP Ti grade 4, ProActive surface.
- Validation: 0 errors, 0 warnings; all image paths exist (19 page snapshots), all edges resolve, all records sourced.
- **Note:** first extractor pass mis-mapped pages due to 2-up spread layout; a gap-fill pass on corrected physical pages recovered digital + biomaterials + dense SKU grids. Uses the newer **universal_v2** schema (more files than the 3 pilot manufacturers).

**Manual review (Neoss):** per-product hero image crops not yet produced (images.main null; page snapshots provide traceability); platform-inferred edges need clinician confirmation; Edge/Wide/Sinus body_shape inferred; LOCATOR/Equator are Zest-brand distributed by Neoss.
