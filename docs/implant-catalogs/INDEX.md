# Implant Catalogs — Download Manifest

Generated: 2026-05-21. Source: `../dental-implant-companies-brochure-index.md`

- **Total PDFs:** 165 (~1.3 GB)
- **Companies with files:** 51 / 70
- **Empty (gated / JS-rendered / blocked):** 19 — see bottom.

> Three passes: (1) direct PDF links, (2) raw-HTML scrape, (3) Playwright JS-render + network capture + click-download. Pass 3 recovered **hiossen** (+10). Files from pass 3 are prefixed `pw-`.

Each company folder has `source.md` (URL, date, status). Multi-PDF folders are `catalog-1.pdf … catalog-N.pdf` (capped at 10 per scraped site); single direct downloads are `catalog.pdf`.

## Companies with downloaded PDFs

| Company | Folder | PDFs |
|---|---|---|
| AB Dental | ab-dental | 1 |
| Adin | adin | 1 |
| Anthogyr | anthogyr | 1 |
| BEGO | bego | 7 |
| Bicon | bicon | 1 |
| BioInfinity | bioinfinity | 1 |
| Biotech Dental | biotech-dental | 1 |
| Blue Sky Bio | blue-sky-bio | 1 |
| bredent medical | bredent-medical | 1 |
| BTK Dental | btk-dental | 1 |
| Camlog / CONELOG | camlog | 10 |
| Cortex Dental | cortex-dental | 1 |
| Cowellmedi | cowellmedi | 1 |
| Dentaurum | dentaurum | 1 |
| Dentin Implants | dentin-implants | 1 |
| Dentium | dentium | 10 |
| Dentsply / Astra Tech EV | dentsply-astra-tech | 1 |
| Galimplant | galimplant | 1 |
| GEASS / OMNY | geass-iess | 1 |
| Global Implant | global-implant | 1 |
| Hiossen | hiossen | 10 |
| IBS / InnoBioSurg | ibs-innobiosurg | 1 |
| IDI Implants Diffusion | idi-implants-diffusion | 1 |
| IML / Immediate Load | iml-immediate-load | 1 |
| Implant Direct | implant-direct | 7 |
| ImplantSwiss | implantswiss | 4 |
| Intra-Lock | intra-lock | 7 |
| iRES | ires | 1 |
| JDentalCare | jdentalcare | 1 |
| Kyocera / FINESIA | kyocera-finesia | 10 |
| Leone | leone | 1 |
| MCI | mci | 10 |
| Medentis / ICX | medentis-icx | 1 |
| MegaGen / AnyRidge | megagen | 1 |
| Mode Medikal | mode-medikal | 8 |
| myplant | myplant | 1 |
| Neodent | neodent | 1 |
| Neoss | neoss | 1 |
| Notch Implant | notch-implant | 2 |
| NucleOSS | nucleoss | 2 |
| Plenum | plenum | 1 |
| SDS Swiss Dental Solutions | sds-swiss-dental-solutions | 10 |
| SGS Dental | sgs-dental | 7 |
| Southern Implants | southern-implants | 10 |
| Sterngold | sterngold | 1 |
| Thommen Medical | thommen-medical | 8 |
| TRI Dental Implants | tri-dental-implants | 1 |
| Trinon / QZA | trinon-qza | 1 |
| Ziacom | ziacom | 1 |
| ZimVie / Zimmer Biomet | zimvie | 10 |

## Empty — need manual / browser fetch

Reason per folder noted in its `source.md`.

| Company | Folder | Why |
|---|---|---|
| Nobel Biocare | nobel-biocare | Akamai/CSP bot wall — challenge page, not PDF |
| Alpha-Bio Tec | alpha-bio-tec | Widen CDN token-gated; 16 links seen but click-download mints no token headless |
| Osstem | osstem | Flipbook/POST-served files; direct paths 404 |
| Straumann | straumann | JS-rendered resource center, no static PDF link |
| Medentika | medentika | JS-rendered downloads page |
| BioHorizons | biohorizons | JS-rendered product index |
| MIS Implants | mis-implants | JS-rendered printed-materials page |
| DIO Implant | dio-implant | JS download center (dynamic list) |
| Neobiotech | neobiotech | JS-rendered product page |
| Keystone Dental | keystone-dental | JS Shopify collection, no static PDF |
| TBR Dental | tbr-dental | MedicalExpo viewer (JS) |
| Sweden & Martina | sweden-martina | MedicalExpo viewer (JS) |
| Point Implant | point-implant | MedicalExpo viewer (JS) |
| B&B Dental | bb-dental | JS-rendered product page |
| BTI Biotechnology Institute | bti-biotechnology-institute | JS-rendered solutions page |
| Global D | global-d | JS-rendered page |
| Euroteknika / LYRA ETK | euroteknika-lyra-etk | JS-rendered page |
| Platon Japan | platon-japan | No public catalog PDF on homepage |
| BiomateSWISS | biomateswiss | JS-gated download list |

## Logs

- `_download-log.csv` — direct-PDF pass (slug, name, type, url, status)
- `_scrape-log.csv` — catalog-page scrape pass (slug, page_url, pdfs_found, pdfs_downloaded)
