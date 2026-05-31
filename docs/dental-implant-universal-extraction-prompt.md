# Task: Universal Dental Implant Brochure Extraction Dataset

You are an expert dental implant catalog extraction agent.

I have downloaded many official dental implant brochures/catalogs locally.

Your task is to scan all brochure PDFs/images/documents, extract **all useful products, tools, components, instruments, prosthetic elements, restorative elements, surgical elements, digital workflow elements, and implants**, then create a clean, structured, source-linked dataset.

The dataset must be generic enough to work across many different dental implant companies, even when companies use different naming conventions.

The main goal is to build a high-quality dataset that helps identify:

- which implant system/variant it is
- which crown/restoration can be used on top of it
- which abutment / Ti-base / MUA / screw / scan body / analog / healing cap / cover screw / impression post is compatible
- which surgical drills, drivers, instruments, kits, adapters, taps, depth gauges, insertion tools, torque tools, and related instruments are used
- which CAD/CAM libraries and digital workflow elements are linked to each implant/platform
- how every element relates to other elements through compatibility rules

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

The exact company folders may differ. Detect manufacturer/company folders automatically.

---

## Output

Create a clean output folder:

```text
./implant-dataset/
  {manufacturer_slug}/
    sources.json
    products.json
    implants.json
    restorative_components.json
    surgical_tools.json
    digital_components.json
    compatibility_edges.json
    compatibility_matrix.json
    extraction_report.md
    images/
      products/
        {product_id}/
          main.png
          catalog_crop_001.png
      implants/
        {implant_id}/
          main.png
          side_view.png
          technical_drawing.png
          catalog_crop_001.png
      tools/
        {tool_id}/
          main.png
          catalog_crop_001.png
      pages/
        source_{source_id}_page_{page}.png
  global_index.json
  global_compatibility_index.json
  extraction_summary.md
```

Every manufacturer folder must have the same structure.

Do not mix manufacturers in one file except:

- `global_index.json`
- `global_compatibility_index.json`
- `extraction_summary.md`

---

# Core Principle

Do not think only in terms of implants.

Think in terms of a **generic catalog graph**:

```text
Product / Element  <---- compatibility relationship ---->  Product / Element
```

Examples:

```text
implant platform RB  <compatible_with>  Ti-base RB
implant BLX RB       <uses_driver>      BLX insertion tool
implant BLX RB       <uses_drill>       BLX drill sequence
Ti-base RB           <supports>         screw-retained single crown
scan body RB         <compatible_with>  BLX RB platform
cover screw RB       <compatible_with>  BLX RB platform
MUA RB               <supports>         full-arch restoration
implant analog RB    <used_for>         lab model workflow
```

This relationship/graph approach is required because every company structures catalog data differently.

---

# Required Extraction Scope

Extract **all catalog elements/tools/products** found in brochures, not only implants.

## 1. Implants

Extract every implant system, implant line, implant family, and implant variant where possible.

Examples:

- bone-level implants
- tissue-level implants
- tapered implants
- cylindrical implants
- conical implants
- short implants
- narrow implants
- wide implants
- zygomatic implants
- mini implants
- ceramic implants
- one-piece implants
- two-piece implants

## 2. Restorative / Prosthetic Components

Extract all components used for crowns, bridges, bars, overdentures, temporary restorations, and full-arch restorations.

Examples:

- abutments
- straight abutments
- angled abutments
- temporary abutments
- healing abutments
- healing caps
- cover screws
- final screws
- clinical screws
- lab screws
- Ti-bases
- Variobase-type components
- UCLA/castable abutments
- multi-unit abutments
- MUA caps
- impression posts
- impression copings
- open-tray transfers
- closed-tray transfers
- implant analogs
- lab analogs
- digital analogs
- scan bodies
- scan posts
- cylinders
- gold cylinders
- temporary cylinders
- bar components
- locator-style attachments
- overdenture attachments
- ball attachments
- retention inserts
- prosthetic caps
- screw channels
- cement-retained components
- screw-retained components

## 3. Crowns / Restorations / Suprastructures

Extract all restoration types and crown-related elements.

Examples:

- single crown
- screw-retained crown
- cement-retained crown
- hybrid crown
- bridge
- full-arch bridge
- full-arch fixed prosthesis
- overdenture
- bar-retained prosthesis
- all-on-x style restoration
- temporary crown
- final crown
- CAD/CAM crown workflow
- chairside restoration
- lab workflow restoration

If the catalog does not list specific crown products but lists restoration compatibility, create a generic restoration element and link it through compatibility rules.

Example:

```json
{
  "id": "generic_single_screw_retained_crown",
  "product_type": "restoration_type",
  "category": "restorative",
  "name": "Single screw-retained crown",
  "generic": true
}
```

## 4. Surgical Tools / Instruments

Extract all surgical tools and instruments.

Examples:

- surgical kit
- drill kit
- guided surgery kit
- pilot drill
- twist drill
- final drill
- profile drill
- countersink
- cortical drill
- tap
- depth gauge
- direction indicator
- parallel pin
- drill extender
- drill stop
- guided drill sleeve
- punch
- tissue punch
- insertion tool
- implant driver
- handpiece driver
- ratchet driver
- torque wrench
- torque ratchet
- screwdriver
- hex driver
- star driver
- prosthetic driver
- carrier
- mount
- adapter
- guide key
- drill guide
- surgical tray

## 5. Digital Workflow Components

Extract all digital dentistry elements.

Examples:

- scan body
- scan post
- digital analog
- CAD/CAM library
- exocad library
- 3Shape library
- Dental Wings library
- guided surgery planning library
- surgical guide sleeve
- digital impression workflow
- model workflow
- milling blank connection
- prefabricated blank
- Ti-base CAD/CAM workflow

## 6. Materials / Biomaterials if Present

If brochures include them, extract but mark them separately.

Examples:

- bone graft material
- membrane
- collagen membrane
- xenograft
- allograft
- synthetic graft
- PRF-related tools
- regenerative instruments

These are not implants, but they may be part of implant surgery catalogs.

---

# Important Rules

1. Use parallel subagents.
   - Create one subagent per manufacturer/company folder.
   - Each subagent works independently.
   - Each subagent writes only to its own output manufacturer folder.
   - After all subagents finish, run a validation/merge agent.

2. Extract only data supported by brochures/catalogs.
   - Do not hallucinate.
   - If a field is not found, use `null`.
   - If a value is inferred from image/text but not explicit, mark `inference_status: "inferred"` and lower confidence.
   - Every important value must reference source pages.

3. Make the structure generic.
   - Use shared field names across all companies.
   - Use generic product categories and relationship types.
   - Preserve original company wording in `raw_name`, `raw_category`, and `source_quote`.

4. Normalize values.
   - Diameters and lengths must be numeric millimeters where possible.
   - Angles must be numeric degrees.
   - Torque must be numeric Ncm where possible.
   - Use arrays for multiple sizes.
   - Keep original units in `raw_text` if conversion is uncertain.

5. Extract and organize images.
   - Extract/crop product photos, implant renderings, drawings, silhouettes, tables, diagrams, and technical drawings.
   - Extract/crop restorative/prosthetic/tool images.
   - Store each image under the correct product folder.
   - Link every image path in JSON using relative paths.
   - Keep source page reference for every image.

6. Preserve traceability.
   - Every product, implant, component, tool, restoration type, and compatibility rule must include source references:
     - source PDF file
     - page number
     - table/section title if available
     - evidence text if available
     - image crop path if applicable

7. Use stable deterministic IDs.
   - Avoid random IDs.
   - Use manufacturer/system/product/category/platform/dimensions/article number where possible.

Example IDs:

```text
straumann_blx_implant_rb_4_0x10
straumann_torcfit_rb_variobase_crown
nobel_n1_base_xeal_np_3_5
dentsply_astra_ev_driver_hex_short
megagen_anyridge_final_drill_4_0
generic_single_screw_retained_crown
```

---

# Controlled Vocabulary

Use these generic categories whenever possible.

## `product_domain`

```text
implant
restorative
surgical
digital
laboratory
regenerative
kit
accessory
generic_restoration
unknown
```

## `product_type`

Examples:

```text
implant
abutment
ti_base
multi_unit_abutment
healing_abutment
cover_screw
prosthetic_screw
lab_screw
impression_post
impression_coping
scan_body
implant_analog
digital_analog
temporary_abutment
temporary_cylinder
final_abutment
ucla_abutment
locator_attachment
ball_attachment
bar_component
crown
bridge
full_arch_restoration
overdenture
drill
tap
countersink
profile_drill
depth_gauge
driver
screwdriver
torque_wrench
adapter
drill_stop
guided_sleeve
surgical_kit
prosthetic_kit
cad_cam_library
surgical_guide_component
membrane
bone_graft
other
```

## `implant_level`

```text
bone_level
tissue_level
transmucosal
subcrestal
crestal
zygoma
mini
one_piece
unknown
```

## `connection_family`

```text
internal
external
conical
morse_taper
internal_hex
external_hex
tri_lobe
octagon
flat_to_flat
indexed
non_indexed
multi_unit
one_piece
unknown
```

## `relationship_type`

Use these for `compatibility_edges.json`.

```text
compatible_with
not_compatible_with
requires
uses
used_with
used_for
supports
restores
placed_with
drilled_with
inserted_with
torqued_with
scanned_with
impressed_with
modeled_with
connected_by
secured_by
replaced_by
alternative_to
part_of_kit
contains
has_platform
has_connection
has_restoration_option
has_digital_workflow
has_surgical_protocol
```

---

# Required JSON Files

Each manufacturer folder must contain the following files:

```text
sources.json
products.json
implants.json
restorative_components.json
surgical_tools.json
digital_components.json
compatibility_edges.json
compatibility_matrix.json
extraction_report.md
```

---

## 1. `sources.json`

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
      "extraction_quality": "high",
      "notes": null
    }
  ]
}
```

---

## 2. `products.json`

This is the **master generic product file**.  
Every extracted item/tool/component/implant/restoration must appear here.

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "products": [
    {
      "id": "straumann_blx_implant_rb_4_0x10",
      "manufacturer": "Straumann",
      "manufacturer_slug": "straumann",

      "product_domain": "implant",
      "product_type": "implant",
      "category": "implant",
      "subcategory": "bone_level_tapered_implant",

      "brand": "Straumann",
      "system": "BLX",
      "line": "BLX",
      "family": null,

      "name": "Straumann BLX Implant RB 4.0 x 10 mm",
      "raw_name": "BLX Implant RB 4.0 / 10 mm",
      "variant": "RB 4.0 x 10 mm",
      "article_number": null,
      "sku": null,
      "catalog_code": null,

      "generic": false,

      "dimensions": {
        "diameter_mm": 4.0,
        "length_mm": 10.0,
        "platform_diameter_mm": null,
        "height_mm": null,
        "gingiva_height_mm": null,
        "angulation_degrees": null,
        "torque_ncm": null,
        "available_diameters_mm": [3.5, 3.75, 4.0, 4.5, 5.0],
        "available_lengths_mm": [6.0, 8.0, 10.0, 12.0, 14.0]
      },

      "connection": {
        "platform": "RB",
        "prosthetic_platform": "RB",
        "connection_type": "TorcFit",
        "connection_family": ["internal", "conical", "indexed"],
        "connection_geometry": null,
        "indexing": null,
        "screw_channel": null
      },

      "material_surface": {
        "material": "Roxolid",
        "titanium_grade": null,
        "ceramic_material": null,
        "surface_type": "SLActive",
        "surface_treatment": null,
        "coating": null,
        "hydrophilic": true,
        "roughness": null
      },

      "implant_geometry": {
        "implant_level": "bone_level",
        "body_shape": "tapered",
        "apex_shape": null,
        "neck_design": null,
        "collar_design": null,
        "thread_type": null,
        "thread_profile": null,
        "thread_pitch_mm": null,
        "thread_depth_mm": null,
        "micro_threads": null,
        "self_tapping": null,
        "cutting_flutes": null
      },

      "clinical_use": {
        "indications": [],
        "contraindications": [],
        "restoration_types": [],
        "bone_quality_recommendations": [],
        "immediate_loading": null,
        "placement_notes": null
      },

      "identification_features": {
        "xray_visible_features": [],
        "visual_features": [],
        "distinguishing_features": [],
        "similar_to": [],
        "not_to_confuse_with": []
      },

      "images": {
        "main": "images/products/straumann_blx_implant_rb_4_0x10/main.png",
        "technical_drawing": null,
        "side_view": null,
        "xray_example": null,
        "catalog_crops": []
      },

      "source_references": [
        {
          "source_id": "straumann_catalog_2025",
          "file_name": "Straumann_Product_Catalog_2025.pdf",
          "page": 42,
          "section": "BLX Implant System",
          "table": "BLX Implant dimensions",
          "evidence_type": "table",
          "source_quote": "RB 4.0 mm implants available in lengths 8, 10, 12 mm...",
          "image_crop_path": null
        }
      ],

      "inference_status": "explicit",
      "confidence": {
        "overall": 0.92,
        "identity": 0.95,
        "dimensions": 0.98,
        "connection": 0.95,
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

## 3. `implants.json`

This file contains only products where `product_type = "implant"`.

Use the same ID as in `products.json`.

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "implants": [
    {
      "id": "straumann_blx_implant_rb_4_0x10",
      "product_ref": "straumann_blx_implant_rb_4_0x10",
      "system": "BLX",
      "implant_name": "Straumann BLX Implant",
      "variant": "RB 4.0 x 10 mm",
      "implant_level": "bone_level",
      "body_shape": "tapered",
      "connection_type": "TorcFit",
      "platform": "RB",
      "diameter_mm": 4.0,
      "length_mm": 10.0,
      "surface_type": "SLActive",
      "material": "Roxolid",
      "compatible_product_ids": [],
      "compatible_restoration_ids": [],
      "compatible_tool_ids": [],
      "source_references": []
    }
  ]
}
```

---

## 4. `restorative_components.json`

This file contains:

- abutments
- Ti-bases
- healing abutments
- cover screws
- impression posts
- scan bodies if used prosthetically
- analogs
- final screws
- temporary cylinders
- MUA components
- crowns/restoration types

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "restorative_components": [
    {
      "id": "straumann_torcfit_rb_variobase_crown",
      "product_ref": "straumann_torcfit_rb_variobase_crown",
      "product_type": "ti_base",
      "component_category": "ti_base",
      "name": "Variobase for Crown",
      "system": "BLX",
      "platform": "RB",
      "connection_type": "TorcFit",
      "article_number": null,

      "restoration_types": [
        "single_crown",
        "screw_retained_crown"
      ],

      "compatible_implant_ids": [],
      "compatible_product_ids": [],
      "compatible_restoration_ids": [],

      "dimensions": {
        "diameter_mm": null,
        "height_mm": null,
        "gingiva_height_mm": null,
        "angulation_degrees": null,
        "torque_ncm": null
      },

      "images": {
        "main": "images/products/straumann_torcfit_rb_variobase_crown/main.png",
        "catalog_crops": []
      },

      "source_references": [],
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

## 5. `surgical_tools.json`

This file contains all surgical tools, instruments, kits, drills, drivers, torque tools, adapters, and guided surgery tools.

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "surgical_tools": [
    {
      "id": "straumann_blx_final_drill_4_0",
      "product_ref": "straumann_blx_final_drill_4_0",
      "product_type": "drill",
      "tool_category": "final_drill",
      "name": "BLX Final Drill 4.0",
      "system": "BLX",
      "article_number": null,

      "used_for": [
        "implant_site_preparation"
      ],

      "compatible_implant_ids": [],
      "compatible_product_ids": [],

      "dimensions": {
        "diameter_mm": 4.0,
        "length_mm": null,
        "working_length_mm": null
      },

      "tool_properties": {
        "guided": null,
        "reusable": null,
        "sterile": null,
        "speed_rpm": null,
        "torque_ncm": null,
        "color_code": null
      },

      "images": {
        "main": "images/products/straumann_blx_final_drill_4_0/main.png",
        "catalog_crops": []
      },

      "source_references": [],
      "confidence": {
        "overall": 0.85,
        "compatibility": 0.75
      },
      "notes": null
    }
  ]
}
```

---

## 6. `digital_components.json`

This file contains digital workflow elements.

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "digital_components": [
    {
      "id": "straumann_torcfit_rb_scan_body",
      "product_ref": "straumann_torcfit_rb_scan_body",
      "product_type": "scan_body",
      "name": "Scan body RB",
      "system": "BLX",
      "platform": "RB",
      "connection_type": "TorcFit",
      "article_number": null,

      "compatible_implant_ids": [],
      "compatible_product_ids": [],
      "cad_cam_libraries": [
        {
          "library_name": "exocad",
          "library_identifier": null,
          "source_reference": null
        }
      ],

      "workflow_use": [
        "intraoral_scan",
        "lab_scan",
        "cad_cam_restoration"
      ],

      "images": {
        "main": "images/products/straumann_torcfit_rb_scan_body/main.png",
        "catalog_crops": []
      },

      "source_references": [],
      "confidence": {
        "overall": 0.85,
        "compatibility": 0.8
      },
      "notes": null
    }
  ]
}
```

---

## 7. `compatibility_edges.json`

This is the most important file for linking all elements generically.

Use it as a graph of product-to-product relationships.

Every compatibility rule must link:

```text
source product -> relationship type -> target product
```

Example:

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "compatibility_edges": [
    {
      "id": "edge_straumann_blx_rb_implant_to_rb_variobase",
      "source_product_id": "straumann_blx_implant_rb_4_0x10",
      "source_product_type": "implant",

      "relationship_type": "compatible_with",

      "target_product_id": "straumann_torcfit_rb_variobase_crown",
      "target_product_type": "ti_base",

      "compatibility_scope": {
        "system": "BLX",
        "platform": "RB",
        "connection_type": "TorcFit",
        "diameter_mm": null,
        "length_mm": null,
        "restoration_type": "single_crown"
      },

      "directionality": "bidirectional",

      "condition": {
        "rule": "Platform and connection must match RB/TorcFit.",
        "required_platform": "RB",
        "required_connection_type": "TorcFit",
        "required_components": [],
        "excluded_components": []
      },

      "source_references": [
        {
          "source_id": "straumann_catalog_2025",
          "file_name": "Straumann_Product_Catalog_2025.pdf",
          "page": 118,
          "section": "Prosthetic compatibility",
          "table": "TorcFit RB prosthetic portfolio",
          "evidence_type": "compatibility_table",
          "source_quote": null,
          "image_crop_path": null
        }
      ],

      "inference_status": "explicit",
      "confidence": 0.88,
      "notes": null
    }
  ]
}
```

Rules:

- Use `compatibility_edges.json` for all relationships:
  - implant to crown/restoration
  - implant to abutment
  - implant to Ti-base
  - implant to scan body
  - implant to analog
  - implant to cover screw
  - implant to healing abutment
  - implant to drills
  - implant to drivers
  - implant to guided surgery sleeves
  - abutment to screw
  - Ti-base to crown/restoration
  - MUA to full-arch restoration
  - scan body to CAD/CAM library
  - kit to contained tools

- If compatibility is only inferred by matching platform/connection, set:
  - `inference_status: "inferred"`
  - confidence <= 0.75
  - explain in notes

- If catalog explicitly says compatibility, set:
  - `inference_status: "explicit"`
  - confidence can be higher

---

## 8. `compatibility_matrix.json`

This is a human-friendly grouped view generated from `compatibility_edges.json`.

```json
{
  "manufacturer": "Straumann",
  "manufacturer_slug": "straumann",
  "compatibility_groups": [
    {
      "id": "straumann_blx_rb_torcfit_group",
      "system": "BLX",
      "platform": "RB",
      "connection_type": "TorcFit",

      "implant_ids": [
        "straumann_blx_implant_rb_4_0x10"
      ],

      "restorative_options": {
        "single_crown": [],
        "bridge": [],
        "full_arch": [],
        "overdenture": [],
        "temporary": []
      },

      "compatible_components": {
        "abutments": [],
        "ti_bases": [],
        "multi_unit_abutments": [],
        "healing_abutments": [],
        "cover_screws": [],
        "prosthetic_screws": [],
        "scan_bodies": [],
        "impression_posts": [],
        "analogs": [],
        "temporary_components": []
      },

      "compatible_tools": {
        "drills": [],
        "taps": [],
        "drivers": [],
        "torque_wrenches": [],
        "screwdrivers": [],
        "guided_surgery_tools": [],
        "kits": []
      },

      "digital_workflow": {
        "cad_cam_libraries": [],
        "scan_bodies": [],
        "digital_analogs": [],
        "guided_surgery_components": []
      },

      "rules": [
        {
          "rule_type": "platform_connection_match",
          "description": "Products in this group are compatible when platform RB and connection TorcFit match.",
          "edge_ids": [],
          "source_references": [],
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

# Attribute Extraction Checklist

For each product/element/tool/component, extract as many relevant fields as possible.

## Identity

- manufacturer
- manufacturer slug
- brand
- product line
- system
- family
- product name
- raw product name
- variant
- article number
- reference number
- SKU
- catalog code
- product category
- product type
- release year if available

## Implant Geometry

- implant level
- body shape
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

## Dimensions

- diameter_mm
- length_mm
- available diameter list
- available length list
- platform diameter
- prosthetic platform
- emergence profile
- gingival height
- abutment height
- post height
- cuff height
- screw length
- drill diameter
- drill length
- working length
- angulation
- torque value

## Connection / Compatibility

- connection type
- connection family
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
- compatible implants
- compatible platforms
- compatible systems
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
- compatible surgical tools
- compatible drills
- compatible drivers
- compatible kits
- CAD/CAM library names
- digital workflow compatibility

## Material / Surface

- material
- titanium grade
- titanium-zirconium alloy
- ceramic/zirconia
- PEEK
- PMMA
- stainless steel
- surface type
- surface treatment
- hydrophilic/hydrophobic
- coating
- roughness if listed

## Surgical Tools

- tool type
- tool category
- used for
- compatible implant system
- compatible implant diameter
- drilling sequence
- drill order
- drill speed
- guided / non-guided
- reusable / single-use
- sterile / non-sterile
- color code
- torque limit
- driver connection
- length
- diameter
- depth markings
- kit membership

## Restorations / Crowns

- restoration type
- screw-retained / cement-retained
- single-unit / multi-unit
- temporary / final
- chairside / lab
- CAD/CAM support
- abutment required
- Ti-base required
- screw required
- allowed platforms
- allowed connections
- allowed systems
- crown material if listed
- minimum restoration height if listed
- screw access channel notes
- angulated screw channel support

## Identification Features

- x-ray visible characteristics
- visual distinguishing characteristics
- implant silhouette
- thread pattern
- apex design
- connection shape
- platform/collar shape
- similar implant systems
- confusion risks
- distinguishing notes from catalog diagrams

## Source / Evidence

- file name
- page number
- section title
- table title
- source quote
- image crop path
- confidence score
- explicit/inferred status

---

# Subagent Workflow

## Main Coordinator

1. Scan `./brochures/`.
2. Detect manufacturer folders.
3. Start one subagent per manufacturer folder.
4. Each subagent writes only to its own output folder.
5. After all subagents finish, run validation/merge agent.
6. Build `global_index.json`.
7. Build `global_compatibility_index.json`.
8. Build `extraction_summary.md`.

## Manufacturer Subagent

For each company folder:

1. Read all PDFs/documents/images.
2. Convert PDF pages to images for visual extraction.
3. Extract text using PDF text extraction.
4. If text extraction is weak, use OCR.
5. Detect sections:
   - implant systems
   - prosthetics
   - restorative components
   - surgical tools
   - surgical kits
   - guided surgery tools
   - digital workflow
   - lab components
   - compatibility tables
   - ordering tables
   - article-number tables
   - technical drawings
   - surgical protocols
6. Extract every product/tool/component row from tables.
7. Extract all implant rows from tables.
8. Extract all prosthetic/restorative component rows.
9. Extract all surgical tool rows.
10. Extract all digital workflow rows.
11. Extract all compatibility rules and create graph edges.
12. Crop relevant images and page snapshots.
13. Save all required JSON files.
14. Write `extraction_report.md`.

## Validation Agent

After all manufacturers are processed:

1. Validate all JSON files.
2. Ensure schema consistency.
3. Check that all image paths exist.
4. Check that all source references contain source ID and page number.
5. Check that IDs are unique globally and per manufacturer.
6. Check diameter/length/angle/torque values are numeric where possible.
7. Check no unsupported hallucinated values exist.
8. Mark missing uncertain values as `null`.
9. Verify every compatibility edge has source references or is marked inferred.
10. Verify every implant links to compatible components/tools/restorations where possible.
11. Verify every crown/restoration links back through required abutments/Ti-bases/platforms.
12. Create `global_index.json`.
13. Create `global_compatibility_index.json`.
14. Create final `extraction_summary.md`.

---

# Generic Compatibility Logic

Use these rules to build compatibility safely.

## Explicit Compatibility

If the brochure says product A is compatible with product B, create an explicit edge:

```json
{
  "relationship_type": "compatible_with",
  "inference_status": "explicit",
  "confidence": 0.9
}
```

## Platform/Connection Inferred Compatibility

If the brochure lists products under the same system/platform/connection but does not explicitly say every variant is compatible, create inferred edges only if reasonable:

```json
{
  "relationship_type": "compatible_with",
  "inference_status": "inferred",
  "confidence": 0.65,
  "notes": "Inferred from same platform RB and connection TorcFit. Manual review recommended."
}
```

## Crown Compatibility

For crowns/restorations, do not assume a crown connects directly to an implant unless the catalog says so.

Usually the chain is:

```text
implant -> platform/connection -> abutment or Ti-base -> crown/restoration
```

Represent this with multiple edges:

```text
implant compatible_with ti_base
ti_base supports single_crown
ti_base secured_by prosthetic_screw
scan_body used_for cad_cam_workflow
cad_cam_workflow supports crown_design
```

If the catalog only says "single crown restoration", create a generic restoration product and link it:

```text
ti_base supports generic_single_screw_retained_crown
abutment supports generic_cement_retained_crown
```

## Surgical Tool Compatibility

For surgical tools, link them to implants through usage:

```text
implant drilled_with drill
implant inserted_with driver
implant torqued_with torque_wrench
implant placed_with surgical_kit
drill part_of_kit surgical_kit
driver part_of_kit surgical_kit
```

## Digital Workflow Compatibility

For digital elements:

```text
implant scanned_with scan_body
scan_body compatible_with platform
scan_body used_for cad_cam_workflow
cad_cam_library supports ti_base
digital_analog used_for lab_model
```

---

# Data Quality Requirements

The final result must be:

- clean
- structured
- machine-readable
- generic across all companies
- easy to update
- traceable to source
- consistent across all manufacturers
- useful for implant identification
- useful for crown/restoration compatibility lookup
- useful for surgical tool planning
- useful for digital workflow lookup

---

# Do Not Do

- Do not guess values without marking them as inferred.
- Do not create fake compatibility.
- Do not claim direct crown-to-implant compatibility if the catalog only supports it through abutments/Ti-bases.
- Do not merge different implant systems incorrectly.
- Do not ignore source references.
- Do not output only summaries.
- Do not leave image paths broken.
- Do not use inconsistent field names between companies.
- Do not omit tools/instruments/kits just because they are not implants.
- Do not ignore article numbers/SKUs.
- Do not lose original catalog terminology.

---

# Final Deliverables

At the end, produce:

```text
./implant-dataset/
  global_index.json
  global_compatibility_index.json
  extraction_summary.md
  {manufacturer_slug}/
    sources.json
    products.json
    implants.json
    restorative_components.json
    surgical_tools.json
    digital_components.json
    compatibility_edges.json
    compatibility_matrix.json
    extraction_report.md
    images/
```

Also print a short final report:

```text
Processed manufacturers: X
Processed source files: X
Extracted products/elements/tools: X
Extracted implants: X
Extracted restorative components: X
Extracted surgical tools: X
Extracted digital components: X
Extracted restoration/crown types: X
Extracted compatibility edges: X
Extracted compatibility groups: X
Images extracted: X
Warnings: X
Errors: X
Manual review items: X
```

---

# Acceptance Criteria

The task is complete only when:

- every manufacturer folder has the same JSON structure
- every extracted product appears in `products.json`
- every implant also appears in `implants.json`
- every restorative component appears in `restorative_components.json`
- every surgical tool appears in `surgical_tools.json`
- every digital component appears in `digital_components.json`
- every compatibility relationship appears in `compatibility_edges.json`
- every implant has source references
- every component/tool/restoration has source references
- every compatibility rule has evidence or is clearly marked inferred
- every extracted image path exists
- every component links to compatible systems/platforms where possible
- crown/restoration compatibility is represented through proper components, not guessed
- JSON files are valid and parseable
- missing data is represented as `null`, not invented
- final summary clearly lists what was extracted and what needs manual review
