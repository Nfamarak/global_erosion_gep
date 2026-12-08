# Input data — sources, versions, and licences

This file documents every input dataset used by the global soil‑erosion
GEP account. **Raw global rasters are not stored in this repository** —
they are large and several carry redistribution restrictions. Instead,
fetch them with `scripts/download_inputs.sh` (open datasets) or the manual
steps noted below (restricted datasets), then run the pipeline. Derived
model outputs and the per‑country integrated results are archived on
Zenodo (see the repository README).

All analysis is performed on an equal‑area Equal Earth grid (EPSG:8857);
SDR is computed at ~1 km on the conditioned DEM and area‑average‑resampled
to the ~6.45 km accounting grid. See the manuscript Methods §2 and
Supplementary Tables S2–S3 for the full processing chain.

## Input datasets

| # | Dataset | Variable(s) | Provider / citation | Version / year | Native res. | CRS (native) | Units | Licence | Redistribute? |
|---|---------|-------------|---------------------|----------------|-------------|--------------|-------|---------|----------------|
| 1 | HydroSHEDS v1 (hydrologically conditioned DEM) | Elevation; D8 drainage direction | WWF / Lehner et al. (2008), hydrosheds.org | v1, 3 arc‑sec | ~90 m (3″) | EPSG:4326 | m | Free, attribution (HydroSHEDS licence) | Yes, with attribution |
| 2 | ESA CCI Land Cover | Land‑cover class (→ USLE C, P) | ESA CCI / Copernicus CDS | 2019 | 300 m | EPSG:4326 | class | Free, ESA CCI terms | Check ESA CCI terms |
| 3 | GloREDa (Global Rainfall Erosivity) | Rainfall erosivity (R) | Panagos et al., JRC ESDAC | latest release | ~1 km / 30″ | EPSG:4326 | MJ·mm·ha⁻¹·h⁻¹·yr⁻¹ | **ESDAC terms — registration required** | **No — link only** |
| 4 | GloSEM (Global Soil Erosion Modelling) | Soil erodibility (K) | Borrelli/Panagos et al., JRC ESDAC | latest release | ~250 m–1 km | EPSG:4326 | t·ha·h·ha⁻¹·MJ⁻¹·mm⁻¹ | **ESDAC terms — registration required** | **No — link only** |
| 5 | SPAM2020 (MapSPAM) | Harvested area, yield, production (42 crops) | IFPRI (2024), mapspam.info / Harvard Dataverse | 2020 release (ref. yr 2020) | ~10 km (5′) | EPSG:4326 | ha, t ha⁻¹, t | CC‑BY‑4.0 | Yes, with attribution |
| 6 | FAOSTAT — Value of Agricultural Production | National crop gross production value (GPV) | FAO (2019), faostat | 2019 | national | — | constant‑2019 USD | CC‑BY‑4.0 (IGO) | Yes, with attribution |
| 7 | World Bank — GDP | National GDP | World Bank (2019) | 2019 | national | — | constant USD | CC‑BY‑4.0 | Yes, with attribution |
| 8 | InVEST SDR model | Actual erosion; avoided erosion | Natural Capital Project, InVEST 3.17.2 | 3.17.2 | — | — | t ha⁻¹ yr⁻¹ | Apache‑2.0 (software) | Software, not data |
| 9 | InVEST biophysical table | ESA‑CCI class → USLE C, P | This study (compiled) | — | — | — | — | Released with this repo | **Yes — in `inputs/biophysical/`** |

## Notes on redistribution

- **Do not re‑host GloREDa or GloSEM** (rows 3–4). The JRC European Soil Data Centre (ESDAC)
  licence requires each user to register and download directly; redistribution via a
  third‑party repository is not permitted. The script prints the ESDAC landing pages and
  the user must accept the ESDAC terms and download manually.
- **ESA CCI Land Cover** (row 2) is free but governed by ESA CCI terms; prefer linking to the
  Copernicus Climate Data Store record rather than copying the raster into the repo.
- **Openly redistributable** (rows 1, 5, 6, 7): HydroSHEDS, SPAM2020, FAOSTAT, World Bank —
  these may be mirrored in the repo if desired, but each is large, so the script downloads
  them on demand instead.
- **Small, redistributable inputs** that *are* kept in the repo: the InVEST biophysical table
  (row 9), the country erosion‑threshold policy (`threshold_policy.csv`), and the crop
  sensitivity‑coefficient table (`elasticity_crops_fao_revised.csv`).

## Expected layout after download

```
inputs/
├── dem/                 # HydroSHEDS conditioned DEM + D8 drainage direction
├── landcover/           # ESA CCI Land Cover 2019
├── erosivity/           # GloREDa R  (manual, ESDAC)
├── erodibility/         # GloSEM K   (manual, ESDAC)
├── crops/spam2020/      # SPAM2020 harvested area, yield, production
├── economic/            # FAOSTAT GPV 2019, World Bank GDP 2019
└── biophysical/         # biophysical table (in repo)
```
