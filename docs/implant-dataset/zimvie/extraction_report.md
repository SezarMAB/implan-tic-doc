# ZimVie (Zimmer Biomet / Biomet 3i) Extraction Report

Date: 2026-05-21
Output: `docs/implant-dataset/zimvie/`
Tooling: poppler (pdfinfo/pdftotext/pdftoppm/pdfimages) + Pillow crop. No OCR used (text layer present in all files).

## Per-file identification

| Source ID | File | Type | Pages | Value | Used for extraction |
|---|---|---|---|---|---|
| zimvie_t3pro_white_paper | catalog-1.pdf | white_paper | 12 | low | No (no product tables) |
| zimvie_t3pro_case_book | catalog-2.pdf | case_book | 12 | low/medium | Page 12 ordering table corroborates T3 PRO Certain SKUs |
| zimvie_tsx_white_paper | catalog-3.pdf | white_paper | 44 | low | No |
| zimvie_jird_t3_compendium | catalog-4.pdf | clinical_compendium | 44 | low | No |
| zimvie_t3_short_reference_list | catalog-5.pdf | reference_list | 2 | low | No (bibliography only) |
| zimvie_tsv_clinical_compendium | catalog-6.pdf | clinical_compendium | 16 | low | No (no ordering tables) |
| zimvie_trabecular_metal_compendium | catalog-7.pdf | clinical_compendium | 40 | low | No (no ordering tables) |
| **zimvie_t3pro_certain_catalog** | catalog-8.pdf | product_catalog | 44 | **high** | **Yes** (implants pp.3-6, restorative pp.29-32) |
| **zimvie_external_hex_catalog** | catalog-9.pdf | ordering_brochure | 16 | **high** | **Yes** (implants p.2, GenTek/GingiHue p.7) |
| **zimvie_tsx_catalog** | catalog-10.pdf | product_catalog | 36 | **high** | **Yes** (implants p.3, restorative pp.4-16) |

All 10 registered in `sources.json` with `processed: true`. The 7 white-paper/compendium/reference files carry no orderable product tables (noted per source).

## Systems covered
- **TSX** (internal hex / NP conical hex) - 6 implant variants by diameter (3.1/3.7/4.1/4.7/5.4/6.0 mmD), platforms NP(2.9)/3.5/4.5 mmD.
- **Certain internal connection** - T3 PRO / T3 / T3+DCD / Full Osseotite / PREVAIL, tapered + parallel-walled (4 family records).
- **External Hex** - T3 tapered, parallel-walled, short (3 records), platforms 3.4/4.1/5.0/6.0 mmP.

## Counts
- Sources: 10 (3 high-value catalogs/brochures, 7 literature)
- Implants: 13
- Prosthetic components: 14
- Compatibility groups: 5 (TSX 3.5 / TSX 4.5 / TSX NP / Certain / External Hex); 6 evidence-backed rules
- Images: 32 PNG (10 rendered pages + 22 crops). All JSON image paths verified to exist on disk.

## Pages processed (rendered & cropped)
- catalog-8: pp. 4, 5, 6 (implant tables + figures)
- catalog-9: pp. 2, 3, 4, 7 (implant tables, GenTek/GingiHue)
- catalog-10: pp. 3, 4, 14, 15, 16 (implants, healing, restorative, ti-base/scan body)

## Needs manual review
1. **Certain restorative SKUs (catalog-8 pp.29-32)**: Express/Flex Ti-Bases, PreFormance Posts, GingiHue, UCLA, patient-specific abutments — per-platform article numbers not reliably captured from the text layer; components recorded with section evidence only (lower confidence).
2. **T3 Short External Hex per-cell article numbers (catalog-9 p.2)**: short-implant SKU cells truncated in text extraction; confirm exact codes against the rendered page.
3. **External Hex implant photos**: ordering page has no isolated implant render; `main` image left null, `catalog_crop_001` holds the table-header band (implant icons) as evidence. Consider sourcing implant renders from another ZimVie asset.
4. **Thread pitch/profile, surface roughness (TSX/Certain)**: not stated in ordering tables; left null. Available in the white papers (catalog-1/3) if needed.
5. **TSV and Trabecular Metal systems**: only clinical compendia available (catalog-6/7) — no orderable dimensions extracted. A TSV/TM product catalog would be needed to add those systems.
6. **Connection geometry naming**: "Certain" recorded as the connection family; precise internal geometry (e.g. internal hex + QuickSeat) inferred from catalog wording — verify against IFU P-IIS086GI.

## Confidence notes
Dimensions and article-number prefixes (high confidence) come directly from ordering tables. Compatibility is conservative — only platform/connection matches stated by the catalogs, never invented cross-system links. Image confidence is lowered where a crop is a multi-variant figure or a table-header band rather than an isolated implant photo.
