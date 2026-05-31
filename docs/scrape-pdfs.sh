#!/usr/bin/env bash
# Scrape link-only catalog pages for embedded PDF links and download them.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)/implant-catalogs"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
LOG="$ROOT/_scrape-log.csv"
echo "slug,page_url,pdfs_found,pdfs_downloaded" > "$LOG"
MAXPDF=10   # cap PDFs per site

# slug|page_url  (the 40 html-only sites)
ENTRIES=(
"straumann|https://www.straumann.com/en/dental-professionals/services/resource-center/catalogs.html"
"zimvie|https://www.zimvie.com/en/dental/dental-implant-systems.html"
"medentika|https://www.straumann.com/medentika/en/dental-professionals/downloads/catalogs.html"
"camlog|https://www.camlog.com/en/service/media-center/documentation/catalogs-and-brochures-conelog"
"biohorizons|https://www.biohorizons.com/Products/Index"
"implant-direct|https://www.implantdirect.com/en-us/id-documents"
"mis-implants|https://www.mis-implants.com/education/learn-online/printed-materials"
"alpha-bio-tec|https://alpha-bio.net/en-int/catalogs"
"ab-dental|https://ab-dent.com/products-catalog/"
"southern-implants|https://southernimplants.com/media-center/catalogs-brochures/"
"bicon|https://www.bicon.com/downloads/d_catalogs.html"
"bego|https://www.bego.com/media-library/catalogs-brochures/"
"thommen-medical|https://www.thommenmedical.com/us-en/dental-professionals/catalogue/product-catalogue"
"osstem|https://www.osstem.de/downloads.php"
"hiossen|https://hiossen.com/download/documents/"
"dentium|https://www.dentiumusa.com/education-resources/catalog-manual"
"dio-implant|https://www.dioimplant.com/support/downloadcenter/list"
"neobiotech|https://neobiotech.com/products-sub/cmi"
"keystone-dental|https://keystonedental.com/collections/2025-print-materials"
"tbr-dental|https://pdf.medicalexpo.com/pdf/tbr-implants-group-74246.html"
"sgs-dental|https://sgs-dental.com/downloads-9/"
"sds-swiss-dental-solutions|https://www.swissdentalsolutions.com/us/documents"
"implantswiss|https://www.implantswiss.com/media"
"sweden-martina|https://pdf.medicalexpo.com/pdf/sweden-martina/zygma/103037-271726.html"
"bb-dental|https://bebdental.it/en/pro/dental-implants/dura-vit-3p/"
"neoss|https://www.neoss.com/resources/10621_28-product-catalogue-uk-2025/"
"nucleoss|https://www.nucleoss.com/en/resources/download/"
"mode-medikal|https://modeimplant.com/download-detail/Catalogs"
"bti-biotechnology-institute|https://bti-biotechnologyinstitute.com/en/solutions/dental/implants"
"global-d|https://www.globald.com/en/implantology/implants-prosthetics/"
"euroteknika-lyra-etk|https://www.lyraetk.com/en/i-am-dentist/dental-implants/"
"intra-lock|https://www.intra-lock.com/Library"
"plenum|https://plenum.bio/en/products/implants"
"kyocera-finesia|https://www.kyocera-medical.co.jp/en/products/dental_implants/catalog.html"
"notch-implant|https://www.notchimplant.de/en/downloads/catalogs/"
"point-implant|https://pdf.medicalexpo.com/pdf/point-implant/point-implant-system-2024-2025-product-catalog/4588624-283667.html"
"platon-japan|https://platon-implant.com/"
"biomateswiss|https://www.biomateswiss.com/download_list/3_4/1"
"mci|https://mci-implants.de/en/downloads/"
)

fetch() { curl -ksSL -A "$UA" --ciphers 'DEFAULT@SECLEVEL=1' --max-time 90 --compressed "$1" 2>/dev/null; }

# resolve relative URL $2 against base page $1
resolve() {
  local base="$1" link="$2"
  case "$link" in
    http://*|https://*) echo "$link" ;;
    //*) echo "https:$link" ;;
    /*) echo "$(echo "$base" | grep -oE '^https?://[^/]+')$link" ;;
    *)  echo "${base%/*}/$link" ;;
  esac
}

for e in "${ENTRIES[@]}"; do
  IFS='|' read -r slug page <<< "$e"
  dir="$ROOT/$slug"; mkdir -p "$dir"
  html=$(fetch "$page")
  # extract candidate pdf links from href/src and bare urls
  mapfile -t raw < <(printf '%s' "$html" \
    | grep -oiE '(href|src|data-[a-z-]*)=["'"'"'][^"'"'"']*\.pdf[^"'"'"']*' \
    | sed -E 's/^[^=]*=["'"'"']//' )
  mapfile -t bare < <(printf '%s' "$html" \
    | grep -oiE 'https?://[^"'"'"' <>]+\.pdf[^"'"'"' <>]*' )
  cand=("${raw[@]}" "${bare[@]}")
  # resolve + dedupe
  declare -A seen=(); urls=()
  for c in "${cand[@]}"; do
    [ -z "$c" ] && continue
    u=$(resolve "$page" "$c")
    u="${u%%#*}"
    [ -n "${seen[$u]:-}" ] && continue
    seen[$u]=1; urls+=("$u")
  done
  found=${#urls[@]}
  echo "[$slug] page scraped — $found pdf link(s) found"
  n=0; ok=0
  {
    echo ""
    echo "## Scraped PDF links ($(date +%Y-%m-%d))"
    [ "$found" -eq 0 ] && echo "- none found in raw HTML (likely JS-rendered or gated)"
  } >> "$dir/source.md"
  for u in "${urls[@]}"; do
    [ "$n" -ge "$MAXPDF" ] && break
    n=$((n+1))
    out="$dir/catalog-$n.pdf"
    code=$(curl -ksSL -A "$UA" --ciphers 'DEFAULT@SECLEVEL=1' --max-time 180 -e "$page" \
      -o "$out" -w "%{http_code}" -s "$u")
    if [ -s "$out" ] && head -c4 "$out" | grep -q "%PDF"; then
      sz=$(stat -c%s "$out"); ok=$((ok+1))
      echo "  OK  catalog-$n.pdf <- $u (${sz}b)"
      echo "- [downloaded] catalog-$n.pdf — $u" >> "$dir/source.md"
    else
      rm -f "$out"
      echo "- [link only] $u" >> "$dir/source.md"
    fi
  done
  echo "$slug,$page,$found,$ok" >> "$LOG"
  unset seen
done
echo "---- scrape done ----"
echo "Log: $LOG"
