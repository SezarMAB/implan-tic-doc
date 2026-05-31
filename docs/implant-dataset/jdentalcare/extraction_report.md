# JDentalCare — Extraction Report

- **Manufacturer:** JDentalCare (Italy)
- **Source:** `catalog.pdf` — "JDEvolution Product Catalogue" (8 pages), source_id `jdentalcare_catalog`
- **Source URL:** https://jdentalcare.com/public/Cataloghi/EN/JDEvolution_Product-Catalogue.pdf (downloaded 2026-05-21)
- **Extraction date:** 2026-05-21

## Pages processed (all 8 rendered @ 200 dpi and reviewed)
| Page | Content |
|------|---------|
| 1 | Cover — JD EVOLUTION, "hexagonal connection", FDA / Made in Italy marks (visual) |
| 2 | Macro-design features, SINGLE PROSTHETIC CONNECTION, **PRODUCT SPECIFICATIONS dimension table** (key) |
| 3 | DRILLING PROTOCOLS tables (maxilla + mandible, healed vs post-extractive, per diameter); margin notes referencing JDEvolution **Plus** short implants L6/L8 |
| 4 | Implants ordering list (machined) + Implants SLA Surface Treatment ordering list |
| 5 | Cover Screw, Healing Abutment (+Bicomponent), Immediate Temporary, Impression Coping (open/closed), Rapid Abutment, Temporary Abutment |
| 6 | GP / Anatomic / Wax-Up / Cobalt-Chrome / Gold / Conical Abutment, Prosthetic Screw |
| 7 | Conical Abutment GP/temporary/replica, TiBase, ScanBody/ScanPost, CAD/CAM interfaces, Pre-milled blank, Implant Replica CAD CAM |
| 8 | Implant Replica, Bone Mill, Implant & Prosthetic Drivers (surgical/tools) |

## Systems covered
- **JDEvolution** — single bone-level implant family, one shared conical + internal-hexagon prosthetic connection across all diameters. Modelled as **1 implant record** with `available_diameters_mm` [3.7, 4.3, 5.0, 6.0] and `available_lengths_mm` [6, 8, 10, 11.5, 13, 15, 18] (per-diameter length availability captured in `length_availability_note`). Surfaces: Machined and SLA.

## Dimension table (page 2, PRODUCT SPECIFICATIONS)
Captured in `implants.json > dimension_table_mm`: implant Ø → tip Ø / platform Ø / abutment-interface Ø. Abutment interface is 3.4 mm for all diameters (confirms single connection). Platform Ø: 3.7 / 4.0 / 4.8 / 5.0.

## Counts
- Sources: **1**
- Implants: **1** (JDEvolution family; 50 distinct machined SKUs + matching SLA SKUs enumerated in ordering list and summarised via code pattern)
- Prosthetic components: **12** category records (cover screw, healing abutment, GP abutment, anatomic abutment, conical abutment/multi-unit, TiBase, scan body, impression coping, implant replica/analog, prosthetic screw, temporary abutment, rapid abutment)
- Compatibility rules: **4** (single-platform match, engaging/non-engaging, conical-abutment secondary platform, torque spec) under 1 compatibility block
- Images: **8 page renders** + **5 cropped product images** (implant main, technical drawing, 2 implant catalog crops, 1 abutment) — all viewed, full subject framed, no blanks

## Crop-quality confirmation
All 5 product crops re-viewed after cutting. `implants/.../main.png` (full implant neck→apex), `technical_drawing.png` (line-art with platform/tip callouts), `catalog_crop_001.png` (Ø3.7/4.3/5.0/6.0 comparison row with labels), `catalog_crop_002.png` (internal-hex connection render), and the anatomic-abutment render are all clean with margins, no clipped apex/title text intruding on subject.

## Needs manual review
1. **JDEvolution Plus short implants** — page 3 drilling-protocol margins reference "Short Implant L 8mm / L 6mm JDEvolution Plus" with codes JDDICS4D / EVDICS6 and sizes Ø3.7/4.3 L6, Ø4.0/4.3 L6. No dedicated ordering rows or full specs appear in this catalogue's text; needs a Plus-specific catalogue to confirm a separate platform/system.
2. **Titanium grade / surface roughness** — not stated; left `null`.
3. **Thread pitch/depth, platform diameter (mm) per implant record, screw torque for every category** — only partially printed; torque captured where explicitly labelled (15/30 Ncm).
4. **Publication year** — not printed in extracted text; `year: null`.
5. **Mechanical drawing exact tip-diameter dual values** for Ø5.0 (3.4 & 3.2) and Ø6.0 (4.4/4.0/3.4) — transcribed from a dense table image; verify against a higher-res source if precision matters.
6. JD Icon and other JDentalCare lines mentioned in the brief are **not present** in this JDEvolution-only catalogue.
