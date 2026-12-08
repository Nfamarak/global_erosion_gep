#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# download_inputs.sh — fetch input datasets for the global soil-erosion GEP
# account. Open datasets are downloaded automatically; restricted datasets
# (ESDAC: GloREDa, GloSEM) print manual instructions — they cannot be
# redistributed and must be downloaded by each user after accepting the
# ESDAC licence. See DATA.md for provenance, versions, and licences.
#
# Usage:   bash scripts/download_inputs.sh [target_dir]
#          (default target_dir = ./inputs)
#
# Requires: bash, curl (or wget), unzip. Large downloads — ensure disk space.
# ---------------------------------------------------------------------------
set -euo pipefail

ROOT="${1:-inputs}"
mkdir -p "$ROOT"/{dem,landcover,erosivity,erodibility,crops/spam2020,economic,biophysical}

say()  { printf '\n\033[1m==> %s\033[0m\n' "$*"; }
note() { printf '    %s\n' "$*"; }

fetch() {  # fetch <url> <out_path>
  local url="$1" out="$2"
  if [[ -s "$out" ]]; then note "exists, skipping: $out"; return 0; fi
  say "Downloading: $out"
  if command -v curl >/dev/null 2>&1; then
    curl -fL --retry 3 -o "$out" "$url"
  else
    wget -O "$out" "$url"
  fi
}

# --- 1. HydroSHEDS conditioned DEM + drainage direction (open, attribution) ---
say "1. HydroSHEDS (conditioned DEM + D8 drainage direction)"
note "Open portal — select the conditioned DEM (CON) and flow-direction (DIR)"
note "continental tiles at 3 arc-second, then place them in $ROOT/dem/"
note "Portal:  https://www.hydrosheds.org/products/hydrosheds"
note "Docs:    Lehner, Verdin & Jarvis (2008)  https://doi.org/10.1029/2008EO100001"
# Example (uncomment and set the exact tile URLs for your region/global merge):
# fetch "https://data.hydrosheds.org/file/hydrosheds-v1-con/<tile>.zip" "$ROOT/dem/<tile>.zip"

# --- 2. ESA CCI Land Cover 2019 (open, ESA CCI terms) ---
say "2. ESA CCI Land Cover 2019 (300 m)"
note "Download the 2019 land-cover map from the Copernicus Climate Data Store:"
note "  https://cds.climate.copernicus.eu/  (dataset: satellite-land-cover)"
note "Project info: https://www.esa-landcover-cci.org/"
note "Place the 2019 NetCDF/GeoTIFF in $ROOT/landcover/"

# --- 3. GloREDa rainfall erosivity (RESTRICTED — ESDAC, manual) ---
say "3. GloREDa — Global Rainfall Erosivity (R)   [MANUAL / ESDAC]"
note "Registration required; redistribution NOT permitted. Download yourself:"
note "  https://esdac.jrc.ec.europa.eu/content/global-rainfall-erosivity"
note "Accept the ESDAC licence, then place the raster in $ROOT/erosivity/"

# --- 4. GloSEM soil erodibility (RESTRICTED — ESDAC, manual) ---
say "4. GloSEM — Global Soil Erosion Modelling (K)  [MANUAL / ESDAC]"
note "Registration required; redistribution NOT permitted. Download yourself:"
note "  https://esdac.jrc.ec.europa.eu/content/global-soil-erosion"
note "Accept the ESDAC licence, then place the K raster in $ROOT/erodibility/"

# --- 5. SPAM2020 (open, CC-BY-4.0) ---
say "5. SPAM2020 — harvested area, yield, production (42 crops)"
note "MapSPAM portal:   https://www.mapspam.info/data/"
note "Harvard Dataverse: search 'SPAM2020 Global' (CC-BY-4.0); copy the DOI"
note "Place the production / harvested-area / yield GeoTIFFs in $ROOT/crops/spam2020/"
# Example (set the Dataverse file URL you obtain):
# fetch "https://dataverse.harvard.edu/api/access/datafile/<id>" "$ROOT/crops/spam2020/spam2020_production.zip"

# --- 6. FAOSTAT — Value of Agricultural Production 2019 (open, CC-BY) ---
say "6. FAOSTAT — Value of Agricultural Production (GPV), 2019"
fetch "https://bulks-faostat.fao.org/production/Value_of_Production_E_All_Data_(Normalized).zip" \
      "$ROOT/economic/FAOSTAT_value_of_production.zip" \
  || note "If the bulk URL changed, download from https://www.fao.org/faostat/en/#data/QV"

# --- 7. World Bank — GDP 2019 (open, CC-BY) ---
say "7. World Bank — GDP (constant USD), 2019"
fetch "https://api.worldbank.org/v2/en/indicator/NY.GDP.MKTP.KD?downloadformat=csv" \
      "$ROOT/economic/worldbank_gdp.zip" \
  || note "If the API changed, download from https://data.worldbank.org/indicator/NY.GDP.MKTP.KD"

# --- 8. InVEST (software, not data) ---
say "8. InVEST 3.17.2 (Sediment Delivery Ratio model)"
note "Install from the Natural Capital Project (Apache-2.0):"
note "  https://naturalcapitalproject.stanford.edu/software/invest"

# --- 9. Biophysical table (in this repo) ---
say "9. InVEST biophysical table (ESA-CCI class -> USLE C, P)"
note "Shipped with the repository at inputs/biophysical/ — no download needed."

say "Done. Datasets marked [MANUAL / ESDAC] must be fetched by hand (rows 3-4)."
note "After downloading, verify paths against the layout in DATA.md, then run the pipeline."
