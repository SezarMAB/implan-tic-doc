#!/usr/bin/env bash
# Download dental implant brochures into structured per-company folders.
# Direct PDF links are downloaded; HTML catalog pages are recorded in source.md.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)/implant-catalogs"
mkdir -p "$ROOT"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
LOG="$ROOT/_download-log.csv"
echo "slug,name,type,url,status" > "$LOG"

# Each entry: slug|name|url
ENTRIES=(
"straumann|Straumann|https://www.straumann.com/en/dental-professionals/services/resource-center/catalogs.html"
"nobel-biocare|Nobel Biocare|https://www.nobelbiocare.com/sites/g/files/wdvifx201/files/89351Catalog2024_Aug28.pdf"
"dentsply-astra-tech|Dentsply Sirona Astra Tech|https://assets.dentsplysirona.com/flagship/en/explore/implantology/implant-systems/astra-tech-implant-system-ev/documents/documents/IMP-Product%20catalog%20Astra%20Tech%20Implant%20System%20EV_32671941-USX-2003.pdf"
"zimvie|ZimVie Zimmer Biomet|https://www.zimvie.com/en/dental/dental-implant-systems.html"
"neodent|Neodent|https://www.straumann.com/content/dam/media-center/neodent/en/documents/catalog/product-catalog/103_neodent_gm_catalogue_en_eU_lr.pdf"
"anthogyr|Anthogyr|https://www.straumann.com/content/dam/media-center/anthogyr/en/documents/catalog/EN_C199_Product-catalog-Axiom_LR.pdf"
"medentika|Medentika|https://www.straumann.com/medentika/en/dental-professionals/downloads/catalogs.html"
"camlog|Camlog|https://www.camlog.com/en/service/media-center/documentation/catalogs-and-brochures-conelog"
"biohorizons|BioHorizons|https://www.biohorizons.com/Products/Index"
"implant-direct|Implant Direct|https://www.implantdirect.com/en-us/id-documents"
"mis-implants|MIS Implants|https://www.mis-implants.com/education/learn-online/printed-materials"
"alpha-bio-tec|Alpha-Bio Tec|https://alpha-bio.net/en-int/catalogs"
"adin|Adin|https://www.adin-implants.com/wp-content/uploads/2025/03/Adin-Product-Catalog-09.pdf"
"ab-dental|AB Dental|https://ab-dent.com/products-catalog/"
"southern-implants|Southern Implants|https://southernimplants.com/media-center/catalogs-brochures/"
"bicon|Bicon|https://www.bicon.com/downloads/d_catalogs.html"
"bego|BEGO Implant Systems|https://www.bego.com/media-library/catalogs-brochures/"
"thommen-medical|Thommen Medical|https://www.thommenmedical.com/us-en/dental-professionals/catalogue/product-catalogue"
"megagen|MegaGen|https://imegagen.com/wp-content/uploads/2019/08/AnyRidge_engweb.pdf"
"osstem|Osstem|https://www.osstem.de/downloads.php"
"hiossen|Hiossen|https://hiossen.com/download/documents/"
"dentium|Dentium|https://www.dentiumusa.com/education-resources/catalog-manual"
"dio-implant|DIO Implant|https://www.dioimplant.com/support/downloadcenter/list"
"neobiotech|Neobiotech|https://neobiotech.com/products-sub/cmi"
"cowellmedi|Cowellmedi|https://www.cowellmedi.com/upload/COWELL%20Implant%20Solution_V.32_Eng_LR.pdf"
"keystone-dental|Keystone Dental|https://keystonedental.com/collections/2025-print-materials"
"blue-sky-bio|Blue Sky Bio|https://blueskybio.com/caffeine/uploads/files/documents/BS-LS-IFU-05-Att%20Ver%203.pdf"
"tri-dental-implants|TRI Dental Implants|https://www.tri-implants.com/download/2025-05-tri_-matrix-catalog-eu-01_web.pdf"
"tbr-dental|TBR Dental|https://pdf.medicalexpo.com/pdf/tbr-implants-group-74246.html"
"sgs-dental|SGS Dental|https://sgs-dental.com/downloads-9/"
"sds-swiss-dental-solutions|SDS Swiss Dental Solutions|https://www.swissdentalsolutions.com/us/documents"
"implantswiss|ImplantSwiss|https://www.implantswiss.com/media"
"sweden-martina|Sweden & Martina|https://pdf.medicalexpo.com/pdf/sweden-martina/zygma/103037-271726.html"
"bb-dental|B&B Dental|https://bebdental.it/en/pro/dental-implants/dura-vit-3p/"
"btk-dental|BTK Dental|https://www.btk.dental/wp-content/uploads/2021/09/IS-MANUAL-ENG-.pdf"
"leone|Leone|https://www.leone.it/english/services/download/XCN-Implantology-product-catalogue-2022.pdf"
"geass-iess|GEASS IESS|https://www.geass.it/files/pdf/impianti%20laser/omny/omny%20classics%20catalogue%20and%20manual_en.pdf"
"neoss|Neoss|https://www.neoss.com/resources/10621_28-product-catalogue-uk-2025/"
"nucleoss|NucleOSS|https://www.nucleoss.com/en/resources/download/"
"mode-medikal|Mode Medikal|https://modeimplant.com/download-detail/Catalogs"
"medentis-icx|Medentis Medical ICX|https://icx-implants.nl/wp-content/uploads/ICX-Implants_mm02627_Productcatalogue_EN_2024.pdf"
"bredent-medical|bredent medical|https://bredent-group.com/wp-content/uploads/2023/03/Prospekt-SKY-Implantatsystem_009991GB_20230207_low.pdf"
"bti-biotechnology-institute|BTI Biotechnology Institute|https://bti-biotechnologyinstitute.com/en/solutions/dental/implants"
"global-d|Global D|https://www.globald.com/en/implantology/implants-prosthetics/"
"biotech-dental|Biotech Dental|https://pro.biotech-dental.com/wp-content/uploads/2024/02/Brochure_Kontact_21x21_02-2024_EN-HD.pdf"
"euroteknika-lyra-etk|Euroteknika LYRA ETK|https://www.lyraetk.com/en/i-am-dentist/dental-implants/"
"jdentalcare|JDentalCare|https://jdentalcare.com/public/Cataloghi/EN/JDEvolution_Product-Catalogue.pdf"
"intra-lock|Intra-Lock|https://www.intra-lock.com/Library"
"plenum|Plenum|https://plenum.bio/en/products/implants"
"ibs-innobiosurg|IBS InnoBioSurg|https://ibsofeurope.com/wp-content/uploads/2021/01/Catalog_Magicore_ENG.pdf"
"kyocera-finesia|Kyocera FINESIA|https://www.kyocera-medical.co.jp/en/products/dental_implants/catalog.html"
"sterngold|Sterngold|https://www.sterngold.com/wp/wp-content/uploads/2018/11/666273-Rev-G-11-1-18.pdf"
"notch-implant|Notch Implant|https://www.notchimplant.de/en/downloads/catalogs/"
"point-implant|Point Implant PointNix|https://pdf.medicalexpo.com/pdf/point-implant/point-implant-system-2024-2025-product-catalog/4588624-283667.html"
"platon-japan|Platon Japan|https://platon-implant.com/"
"ires|iRES|https://www.en.ires.dental/wp-content/uploads/2024/08/IresImplantCatalog_07-2024_EN.pdf"
"idi-implants-diffusion|IDI Implants Diffusion International|https://betamedical.info/wp-content/uploads/pdf/01-home.pdf"
"trinon-qza|Trinon QZA|https://trinon.com/fileadmin/bilder/PDF/QZA-Implant-Catalog.pdf"
"cortex-dental|Cortex Dental|https://cortex-dental.com/wp-content/uploads/2025/04/AC-CATALOGENG.pdf"
"galimplant|Galimplant|https://www.galimplant.com/wp-content/uploads/2021/01/catalogo-ingles-implantes.pdf"
"dentin-implants|Dentin Implants|https://dentin.biz/wp-content/uploads/2017/05/DENTIN-catalog_2017.pdf"
"bioinfinity|BioInfinity|https://bioinfinityimplants.com/dosyalar/2023/3/bioinfinity-e-catalog-r03.pdf"
"biomateswiss|BiomateSWISS|https://www.biomateswiss.com/download_list/3_4/1"
"myplant|myplant|https://www.myplant-dental.com/wp-content/uploads/2022/02/myPlant-two_product-catalogue_UK_web.pdf"
"global-implant|Global Implant Made in Germany|https://www.global-implant.com/myfiles/GLOBAL-NEW-CATALOGUE.pdf"
"ziacom|Ziacom|https://ziacom.com/Biblioteca/en/Catalogue-Galaxy.pdf"
"mci|MCI|https://mci-implants.de/en/downloads/"
"dentaurum|Dentaurum|https://www.dentaurum.de/files/989-965-20.pdf"
"iml-immediate-load|IML Immediate Load|https://www.iml.swiss/docs/1590590630.pdf"
)

dl() {
  local slug="$1" name="$2" url="$3"
  local dir="$ROOT/$slug"
  mkdir -p "$dir"
  # write source.md
  cat > "$dir/source.md" <<EOF
# $name

- Slug: $slug
- Source URL: $url
- Download date: $(date +%Y-%m-%d)
EOF

  if [[ "$url" == *.pdf || "$url" == *.PDF || "$url" == *.pdf?* ]]; then
    local out="$dir/catalog.pdf"
    local code
    code=$(curl -L -A "$UA" --max-time 180 -e "$url" \
      -o "$out" -w "%{http_code}" -s "$url")
    if [[ -s "$out" ]] && head -c4 "$out" | grep -q "%PDF"; then
      echo "OK  $slug ($code)"
      echo "$slug,\"$name\",pdf,$url,ok-$code" >> "$LOG"
      echo "- Local file: catalog.pdf (downloaded ok, http $code)" >> "$dir/source.md"
    else
      local sz; sz=$(stat -c%s "$out" 2>/dev/null || echo 0)
      echo "BAD $slug ($code, ${sz}b, not-pdf)"
      echo "$slug,\"$name\",pdf,$url,fail-$code-notpdf" >> "$LOG"
      echo "- Local file: FAILED (http $code, not a PDF) — fetch manually" >> "$dir/source.md"
      mv "$out" "$dir/catalog.download.html" 2>/dev/null || rm -f "$out"
    fi
  else
    echo "WEB $slug (html catalog page — recorded link only)"
    echo "$slug,\"$name\",html,$url,link-only" >> "$LOG"
    echo "- Type: HTML catalog/download page — no direct PDF; visit URL to fetch." >> "$dir/source.md"
  fi
}

for e in "${ENTRIES[@]}"; do
  IFS='|' read -r slug name url <<< "$e"
  dl "$slug" "$name" "$url"
done

echo "---- done ----"
echo "Log: $LOG"
