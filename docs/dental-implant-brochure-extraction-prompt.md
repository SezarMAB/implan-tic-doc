# Task: Deep Dental Implant Brochure Extraction Dataset

You are an expert dental implant data extraction agent.

I have downloaded many official dental implant brochures/catalogs locally.  
Your task is to scan all brochure PDFs/images/documents, extract clean structured metadata for every implant system and implant variant, extract/crop the relevant implant and prosthetic/crown/abutment photos, and save the result in a consistent JSON structure.

The goal is to build a high-quality dataset that can later help identify:

- which implant it is from X-ray / visual characteristics
- which prosthetic components, abutments, crowns, scan bodies, healing caps, cover screws, impression posts, analogs, Ti-bases, multi-unit abutments, and related components can be used with it
- what connection/platform/library compatibility exists

---

## Input

Root folder containing company folders and brochures:

```text
./brochures/
  straumann/
    *.pdf
  nobel-biocare/
    *.pdf
  dentsply-sirona/
    *.pdf
  ...
```

The exact company folders may differ. Detect them automatically.

---

## Output

Create a clean output folder:

```text
./implant-dataset/
  {manufacturer_slug}/
    sources.json
    implants.json
    prosthetic_components.json
    compatibility_matrix.json
    extraction_report.md
    images/
      implants/
        {implant_id}/
          main.png
          side_view.png
          technical_drawing.png
          catalog_crop_001.png
      prosthetics/
        {component_id}/
          main.png
          catalog_crop_001.png
      pages/
        source_{source_id}_page_{page}.png
  global_index.json
  extraction_summary.md
```

Every company must have the same structure.

Do not mix companies in one JSON file except `global_index.json`.

---

## Important Rules

1. Use parallel subagents.
   - Create one subagent per manufacturer/company folder.
   - Each subagent works independently.
   - After all subagents finish, run a validation/merge agent.

2. Extract only data supported by brochures/catalogs.
   - Do not hallucinate.
   - If a field is not found, use `null`.
   - If inferred from image/text but not explicit, set confidence lower and explain in `notes`.
   - Every important value must reference its source page.

3. Normalize values.
   - Diameters and lengths must be numeric millimeters.
   - Use arrays for multiple sizes.
   - Use controlled values where possible.
   - Keep original catalog wording in `raw_text` or `source_quote`.

4. Extract and organize images.
   - Extract/crop implant photos, renderings, drawings, silhouettes, and technical diagrams.
   - Extract/crop prosthetic/crown/abutment/component images.
   - Store each image under the correct manufacturer folder.
   - Link every image path in JSON using relative paths.
   - Keep source page reference for every image.

5. Focus on implant identification and prosthetic compatibility.
   - Do not only extract marketing text.
   - Prioritize technical product tables, implant dimension tables, platform tables, connection diagrams, prosthetic compatibility tables, article numbers, and system overview pages.

6. Preserve traceability.
   - Every implant and component must include source references:
     - source PDF file
     - page number
     - table/section title if available
     - evidence text if available
     - image crop path if applicable

7. Make the dataset easy to update.
   - Use stable deterministic IDs.
   - Use manufacturer/system/type/diameter/length in IDs when possible.
   - Avoid random IDs unless no stable info exists.

Example ID format:

```text
straumann_blx_bone_level_tapered_nc_3_75x10
nobel_replace_conical_connection_rp_4_3x11_5
```

---

## Required JSON Schemas

### `sources.json`

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "sources": [
    {
      "source_id": "straumann_catalog_2025",
      "file_name": "Straumann_Product_Catalog_2025.pdf",
      "file_path": "../../brochures/straumann/Straumann_Product_Catalog_2025.pdf",
      "document_title": "Straumann Product Catalog 2025",
      "document_type": "product_catalog",
      "language": "en",
      "year": 2025,
      "page_count": 320,
      "processed": true,
      "notes": null
    }
  ]
}
```

---

### `implants.json`

Create one object per implant variant where possible.

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "implants": [
    {
      "id": "straumann_blx_bone_level_tapered_rb_4_0x10",
      "manufacturer": "Straumann",
      "brand": "Straumann",
      "system": "BLX",
      "implant_name": "Straumann BLX Implant",
      "implant_variant": "RB 4.0 x 10 mm",
      "article_number": null,

      "implant_level": "bone_level",
      "body_shape": "tapered",
      "apex_shape": null,
      "neck_design": null,
      "collar_design": null,

      "connection_type": "TorcFit",
      "connection_geometry": null,
      "platform": "RB",
      "platform_diameter_mm": null,
      "prosthetic_platform": "RB",
      "indexing": null,

      "surface_type": "SLActive",
      "material": "Roxolid",
      "thread_type": null,
      "thread_profile": null,
      "thread_pitch_mm": null,
      "self_tapping": null,
      "cutting_flutes": null,

      "diameter_mm": 4.0,
      "length_mm": 10.0,
      "available_diameters_mm": [3.5, 3.75, 4.0, 4.5, 5.0],
      "available_lengths_mm": [6.0, 8.0, 10.0, 12.0, 14.0],

      "indications": [],
      "bone_quality_recommendations": [],
      "drilling_protocol_reference": null,

      "compatible_components": {
        "abutments": [],
        "ti_bases": [],
        "scan_bodies": [],
        "healing_abutments": [],
        "cover_screws": [],
        "impression_posts": [],
        "analogs": [],
        "multi_unit_abutments": [],
        "temporary_abutments": [],
        "screws": [],
        "crowns_or_restorations": []
      },

      "cad_cam_libraries": [],
      "prosthetic_notes": null,

      "identification_features": {
        "xray_visible_features": [],
        "visual_features": [],
        "distinguishing_features": [],
        "similar_to": [],
        "not_to_confuse_with": []
      },

      "images": {
        "implant_main": "images/implants/straumann_blx_bone_level_tapered_rb_4_0x10/main.png",
        "implant_side_view": null,
        "technical_drawing": null,
        "xray_example": null,
        "catalog_crops": []
      },

      "source_references": [
        {
          "source_id": "straumann_catalog_2025",
          "file_name": "Straumann_Product_Catalog_2025.pdf",
          "page": 42,
          "section": "BLX Implant System",
          "evidence_type": "table",
          "source_quote": "RB 4.0 mm implants available in lengths 8, 10, 12 mm..."
        }
      ],

      "confidence": {
        "overall": 0.92,
        "dimensions": 0.98,
        "connection": 0.95,
        "surface": 0.85,
        "compatibility": 0.75,
        "images": 0.9
      },

      "notes": null,
      "last_updated": "YYYY-MM-DD"
    }
  ]
}
```

---

### `prosthetic_components.json`

Extract all prosthetic/restorative components that can be connected to implants.

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "components": [
    {
      "id": "straumann_rb_variobase_crown",
      "manufacturer": "Straumann",
      "system": "BLX",
      "component_category": "ti_base",
      "component_name": "Variobase for Crown",
      "article_number": null,

      "compatible_systems": ["BLX"],
      "compatible_platforms": ["RB"],
      "compatible_connection_type": "TorcFit",

      "restoration_type": [
        "single_crown"
      ],

      "use_case": [
        "screw_retained_crown",
        "cad_cam_restoration"
      ],

      "material": "Titanium",
      "gingiva_height_mm": null,
      "angulation_degrees": null,
      "diameter_mm": null,
      "height_mm": null,

      "compatible_implant_ids": [],

      "images": {
        "main": "images/prosthetics/straumann_rb_variobase_crown/main.png",
        "catalog_crops": []
      },

      "source_references": [
        {
          "source_id": "straumann_catalog_2025",
          "file_name": "Straumann_Product_Catalog_2025.pdf",
          "page": 120,
          "section": "Variobase Prosthetics",
          "evidence_type": "table",
          "source_quote": null
        }
      ],

      "confidence": {
        "overall": 0.9,
        "compatibility": 0.85,
        "dimensions": 0.7
      },

      "notes": null
    }
  ]
}
```

---

### `compatibility_matrix.json`

This file should make it easy to know which crown/prosthetic part can be used on which implant/platform.

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "compatibility": [
    {
      "id": "straumann_blx_rb_torcfit_compatibility",
      "system": "BLX",
      "implant_platform": "RB",
      "connection_type": "TorcFit",

      "compatible_implant_ids": [],

      "compatible_component_categories": {
        "single_crown": [],
        "bridge": [],
        "full_arch": [],
        "ti_base": [],
        "multi_unit_abutment": [],
        "scan_body": [],
        "healing_abutment": [],
        "cover_screw": [],
        "impression_post": [],
        "analog": []
      },

      "rules": [
        {
          "rule_type": "platform_match",
          "description": "Components marked RB/TorcFit are compatible with BLX RB implants unless catalog states otherwise.",
          "source_reference": {
            "source_id": "straumann_catalog_2025",
            "page": 118
          },
          "confidence": 0.8
        }
      ],

      "warnings": [],
      "notes": null
    }
  ]
}
```

---

### `global_index.json`

```json
{
  "dataset_name": "Dental Implant Brochure Extraction Dataset",
  "created_at": "YYYY-MM-DD",
  "root_input_folder": "./brochures",
  "root_output_folder": "./implant-dataset",
  "manufacturers": [
    {
      "manufacturer": "Straumann",
      "manufacturer_slug": "straumann",
      "implant_count": 0,
      "component_count": 0,
      "source_count": 0,
      "folder": "straumann/",
      "implants_json": "straumann/implants.json",
      "prosthetic_components_json": "straumann/prosthetic_components.json",
      "compatibility_matrix_json": "straumann/compatibility_matrix.json"
    }
  ]
}
```

---

## Attribute Extraction Checklist

For each implant, extract as many of these as possible.

### Identity

- manufacturer
- brand
- product line
- system
- implant name
- implant variant
- article number / reference number / SKU
- catalog code
- release year if available

### Geometry

- implant level: bone-level, tissue-level, transmucosal, zygomatic, mini, narrow, short, etc.
- body shape: tapered, cylindrical, conical, parallel-walled, hybrid
- coronal shape
- apical shape
- apex design
- collar design
- neck design
- micro-thread presence
- thread type
- thread pitch
- thread depth
- thread profile
- cutting flutes
- self-drilling / self-tapping features
- macro-design notes

### Dimensions

- diameter_mm
- length_mm
- available diameter list
- available length list
- platform diameter
- prosthetic platform
- emergence profile
- gingival height options if relevant

### Connection / Prosthetics

- connection type
- connection geometry
- internal/external connection
- conical connection
- morse taper
- internal hex
- external hex
- trilobe
- octagon
- indexed / non-indexed
- platform name
- prosthetic platform
- compatible abutments
- compatible Ti-bases
- compatible scan bodies
- compatible healing abutments
- compatible cover screws
- compatible impression posts
- compatible analogs
- compatible screws
- compatible multi-unit abutments
- compatible temporary abutments
- compatible crowns/restoration types
- CAD/CAM library names
- digital workflow compatibility
- torque values if listed

### Material / Surface

- material
- titanium grade
- titanium-zirconium alloy
- ceramic/zirconia
- surface type
- surface treatment
- hydrophilic/hydrophobic
- coating
- roughness if listed

### Clinical / Identification

- indications
- contraindications if listed
- recommended placement
- immediate loading support
- bone type recommendations
- drilling protocol references
- x-ray visible characteristics
- visual distinguishing characteristics
- similar implant systems
- confusion risks

### Source / Evidence

- file name
- page number
- section title
- table title
- source quote
- image crop path
- confidence score

---

## Subagent Workflow

### Main Coordinator

1. Scan `./brochures/`.
2. Detect manufacturer folders.
3. Start one subagent per manufacturer folder.
4. Each subagent writes only to its own output folder.
5. After subagents finish, run validation agent.
6. Build `global_index.json`.
7. Build `extraction_summary.md`.

### Manufacturer Subagent

For each company folder:

1. Read all PDFs/documents/images.
2. Convert PDF pages to images for visual extraction.
3. Extract text using PDF text extraction.
4. If text extraction is weak, use OCR.
5. Detect sections:
   - implant systems
   - prosthetics
   - components
   - compatibility tables
   - ordering tables
   - technical drawings
   - surgical protocols
6. Extract implant rows from tables.
7. Extract prosthetic component rows from tables.
8. Extract compatibility rules.
9. Crop relevant images.
10. Save:
   - `sources.json`
   - `implants.json`
   - `prosthetic_components.json`
   - `compatibility_matrix.json`
   - `extraction_report.md`

### Validation Agent

After all manufacturers are processed:

1. Validate all JSON files.
2. Ensure schema consistency.
3. Check that all image paths exist.
4. Check that all source references contain source ID and page number.
5. Check that IDs are unique.
6. Check diameter/length values are numeric.
7. Check no unsupported hallucinated values exist.
8. Mark missing uncertain values as `null`.
9. Create `global_index.json`.
10. Create final `extraction_summary.md`.

---

## Data Quality Requirements

The final result must be:

- clean
- structured
- machine-readable
- easy to update
- traceable to source
- consistent across all companies
- useful for implant identification
- useful for prosthetic/crown compatibility lookup

---

## Do Not Do

- Do not guess values without marking them as inferred.
- Do not create fake compatibility.
- Do not merge different implant systems incorrectly.
- Do not ignore source references.
- Do not output only summaries.
- Do not leave image paths broken.
- Do not use inconsistent field names between companies.

---

## Final Deliverables

At the end, produce:

```text
./implant-dataset/
  global_index.json
  extraction_summary.md
  {manufacturer_slug}/
    sources.json
    implants.json
    prosthetic_components.json
    compatibility_matrix.json
    extraction_report.md
    images/
```

Also print a short final report:

```text
Processed manufacturers: X
Processed source files: X
Extracted implants: X
Extracted prosthetic components: X
Extracted compatibility rules: X
Images extracted: X
Warnings: X
Errors: X
```

---

## Acceptance Criteria

The task is complete only when:

- every manufacturer folder has the same JSON structure
- every implant has source references
- every extracted image path exists
- every component links to compatible systems/platforms where possible
- every compatibility rule has evidence
- JSON files are valid and parseable
- missing data is represented as `null`, not invented
- final summary clearly lists what was extracted and what needs manual review
