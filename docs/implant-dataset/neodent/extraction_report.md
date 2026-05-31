# Neodent — Extraction Report

- Source: `catalog.pdf` (Neodent Grand Morse Product Catalogue, EN), 194 pages, Adobe InDesign 21.0, ~Dec 2025.
- source_id: `neodent_catalog`
- Extraction date: 2026-05-21
- Tooling: poppler (`pdfinfo`, `pdftotext -layout`, `pdftoppm`) + Pillow crop tool. **No OCR used / available.**

## Text extraction quality
- Text layer present on 179/194 pages (~191k chars). `pdftotext -layout` reliably recovered ordering/article tables (e.g. p47, p49, p51, p133, p151) and product-feature pages. **Strong, not weak.**
- Graphically dense overview pages (p41, p52–67) keep article numbers but lose visual layout context; component dimensions in these grids were captured as arrays where the table made the axis explicit.

## Pages processed
- Implant systems / design: 38–40 (GM connection, surfaces), 44–45 (NeoPoros/Acqua), 46–47 (Helix GM), 48–49 (Drive GM), 50–51 (Titamax GM), 126–127 & 133 (Helix GM Narrow / NGM), 144–145 & 151 (Helix Short / HS).
- Prosthetics: 41 (restorative portfolio overview), 52 (Mini Conical), 53 (GM Abutment), 54 (Micro Abutment), 55–58 (Titanium Bases), 59 (Universal Abutment), 60–67 (other abutments/measurements).
- Surgical/prosthetic kits & analog/scanbody article lists: 69, 73.
- Rendered to PNG (`images/pages/`): 40, 46, 47, 48, 49, 50, 51, 52, 55, 56, 59, 126, 133, 144, 151 (15 pages).

## Systems covered (Grand Morse line — task scope)
| System | id | Diameters (mm) | Lengths (mm) | Surface |
|---|---|---|---|---|
| Helix GM | neodent_helix_gm | 3.5–7.0 | 8–18 | Acqua / NeoPoros |
| Drive GM | neodent_drive_gm | 3.5/4.3/5.0 | 8–18 | Acqua / NeoPoros |
| Titamax GM | neodent_titamax_gm | 3.5/3.75/4.0/5.0 | 7–17 | Acqua / NeoPoros |
| Helix GM Narrow (NGM) | neodent_helix_gm_narrow | 2.9 | 10/12/14 | Acqua |
| Helix Short (HS) | neodent_helix_short_gm | 3.75–7.0 | 4.0/5.5/7.0/8.5 | Acqua |

## Counts
- sources: 1
- implants: 5 (one object per model with diameter×length size matrices in arrays)
- prosthetic components: 13
- compatibility rules (platform groups): 3 (GM, NGM, HS)
- images: 15 page renders + 6 implant crops + 3 prosthetic crops = **24** (9 linked into JSON, all paths verified on disk)

## Connection / platform findings
- **One GM prosthetic platform** for all standard GM implants regardless of diameter (p39). GM = 16° Morse taper + internal indexation + platform switching (p38).
- **GM Narrow (NGM)** and **Helix Short (HS)** are **separate platforms** — components are NOT cross-compatible with standard GM. NGM adds an internal hexagonal index.

## Needs manual review
1. **Per-SKU implant objects**: variants are stored as arrays. If one object per diameter×length SKU is required, expand using the article grids on p47 (Helix GM, incl. Control System article set), p49 (Drive GM), p51 (Titamax GM), p133 (Narrow), p151 (Short). Article numbers were captured in `article_number_note` rather than per-row IDs.
2. **NGM and HS prosthetics**: only the Ti-base of each was modelled. Full NGM component set (Micro/Universal/Temporary/Healing/Attachment) is on p134–139; full HS set (Mini Conical, Exact, Custom Abutment, Healing) on p152–157 — not individually extracted. Their per-SKU article numbers were not transcribed.
3. **GM component dimensions**: gingiva heights / diameters captured from grids; absolute heights and emergence diameters for some abutments left `null` where the dense graphic layout did not state them unambiguously.
4. **Image crops**: implant renders are marketing photos (good for visual ID, not metric). Helix Short crop is the 4.0/5.5/7.0/8.5 mm comparison row (p144). No technical line drawings with measurements were cropped except a Helix design-detail figure (p40). The "Measurements GM" pages (66–67) contain dimensioned drawings worth a dedicated crop pass.
5. **Other systems out of scope** (present in catalog, not extracted): Zi Ceramic implant system (p6–23), Zygoma GM / GM Zygoma-S (p111–112), EasyGuide guided surgery, NeoArch, NeoConvert, RevEx, DirectFit, Bone Grafting, Orthodontic Anchorage.
6. `source.md` is **stale** — it reports the download failed (HTTP 403), but a valid 26 MB `catalog.pdf` is present and was used.

## Confidence summary
- Dimensions & connection: high (0.9–0.95) — from explicit tables/feature text.
- Compatibility: medium-high (0.75–0.85) — driven by the catalog's "one platform" statement; cross-platform exclusions explicit.
- Images: medium (0.75–0.85) — marketing renders, fractional crops verified visually for Helix GM and Helix GM Narrow.
