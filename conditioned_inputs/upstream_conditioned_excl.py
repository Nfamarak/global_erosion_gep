#!/usr/bin/env python3
"""
upstream_conditioned_excl.py -- receiving-pixel-EXCLUDED variant of
upstream_conditioned.py, for Reviewer 2's double-counting / independence test
(Major comment 1, required revision #4).

Identical to upstream_conditioned.py except for the share definition. Under D8
accumulation each pixel drains through itself, so the accumulated avoided and
potential erosion AT a receiving pixel already include that pixel's own local
contribution. The headline upstream share keeps it:

    UPS            = acc_avoided / acc_potential

This script removes the receiving pixel from its own upslope set, so the share
reflects ONLY genuinely upstream (upslope, non-local) protection:

    UPS_excl       = (acc_avoided - local_avoided) / (acc_potential - local_potential)

both clipped to [0, 1]. local_* are exactly the per-pixel weights that were
accumulated (avo_w / pot_w), so the subtraction is exact, not an approximation.
Pixels whose entire contributing area is just themselves (acc == local) have a
zero-or-undefined denominator after exclusion and are set to 0 (no upstream
protection delivered from elsewhere), which is the correct interpretation.

The in-use upstream_conditioned.py is left untouched. Run this to produce the
excluded share raster, then re-value exactly as the headline run (Section B
prevention shares -> value_from_shares in percrop mode) and compare the combined
total to the headline 59.913 B. See README_receiving_pixel.md for the recipe.

Usage (same arguments as upstream_conditioned.py, plus optional --out-incl):
    python -I upstream_conditioned_excl.py \
        --flowdir   flowdir_pgp.tif \
        --avoided   avoided_erosion_conddem1km_2019.tif \
        --potential usle_conddem1km_2019.tif  --potential-is-actual \
        --out       upstream_prevention_share_conditioned_EXCL.tif \
        --analysis-template usle_on_analysis_grid.tif \
        [--out-incl upstream_prevention_share_conditioned_INCL.tif]  # cross-check

Requires: pygeoprocessing, rasterio, numpy (same conda env as the SDR run).
"""
import argparse, os, sys, tempfile
import numpy as np
try:
    import rasterio
    from rasterio.warp import reproject, Resampling
    import pygeoprocessing as pgp
    import pygeoprocessing.routing as routing
except ImportError as e:
    sys.exit(f"missing dependency ({e}). Needs pygeoprocessing, rasterio, numpy "
             "(use the same conda env as the SDR run, e.g. gep_InVEST).")


def resample_to(src_path, like_path, dst_path, resampling):
    with rasterio.open(like_path) as like:
        dst_crs, dst_t, W, H = like.crs, like.transform, like.width, like.height
    with rasterio.open(src_path) as src:
        ndv = src.nodata if src.nodata is not None else -9999.0
        dst = np.full((H, W), ndv, dtype="float32")
        reproject(source=rasterio.band(src, 1), destination=dst,
                  src_transform=src.transform, src_crs=src.crs, src_nodata=ndv,
                  dst_transform=dst_t, dst_crs=dst_crs, dst_nodata=ndv,
                  resampling=resampling, num_threads=4)
        prof = dict(driver="GTiff", height=H, width=W, count=1, dtype="float32",
                    crs=dst_crs, transform=dst_t, nodata=ndv, compress="deflate",
                    tiled=True, BIGTIFF="YES")
    with rasterio.open(dst_path, "w", **prof) as d:
        d.write(dst, 1)
    return dst_path, ndv


def nonneg_weight(src_path, dst_path):
    """Weight raster for flow accumulation: nodata/negatives -> 0."""
    with rasterio.open(src_path) as s:
        a = s.read(1).astype("float64"); ndv = s.nodata
        prof = s.profile.copy()
    a = np.where(np.isfinite(a) & (a != ndv) & (np.abs(a) < 1e30), np.maximum(a, 0.0), 0.0)
    prof.update(dtype="float32", nodata=-1.0, compress="deflate", tiled=True, BIGTIFF="YES")
    with rasterio.open(dst_path, "w", **prof) as d:
        d.write(a.astype("float32"), 1)
    return dst_path


def _write_share(na, den, prof, out_path):
    with np.errstate(divide="ignore", invalid="ignore"):
        share = np.where(den > 0, na / den, 0.0)
    share = np.clip(np.where(np.isfinite(share), share, 0.0), 0.0, 1.0).astype("float32")
    prof = dict(prof); prof.update(dtype="float32", nodata=-9999.0, compress="deflate",
                                   tiled=True, BIGTIFF="YES")
    with rasterio.open(out_path, "w", **prof) as d:
        d.write(share, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--flowdir", required=True, help="pygeoprocessing-encoded D8 (from remap_flowdir.py)")
    ap.add_argument("--avoided", required=True)
    ap.add_argument("--potential", required=True, help="potential/RKLS erosion (bare soil)")
    ap.add_argument("--potential-is-actual", action="store_true",
                    help="set if --potential is ACTUAL (USLE); then potential = avoided + actual")
    ap.add_argument("--out", required=True, help="receiving-pixel-EXCLUDED share (the test raster)")
    ap.add_argument("--out-incl", default=None,
                    help="optional: also write the INCLUDED share, to confirm it reproduces the headline")
    ap.add_argument("--analysis-template", default=None,
                    help="optional raster whose grid the final share(s) are resampled to (~6.45 km)")
    ap.add_argument("--workdir", default=None)
    args = ap.parse_args()

    work = args.workdir or tempfile.mkdtemp(prefix="ups_excl_")
    os.makedirs(work, exist_ok=True)
    print("[work]", work)
    fd = args.flowdir

    # 1. erosion rasters -> onto the flow grid
    print("[resample] erosion rasters onto conditioned flow grid")
    avo_g, _ = resample_to(args.avoided, fd, os.path.join(work, "avo_on_fd.tif"), Resampling.nearest)
    pot_g, _ = resample_to(args.potential, fd, os.path.join(work, "pot_on_fd.tif"), Resampling.nearest)
    if args.potential_is_actual:
        with rasterio.open(avo_g) as A, rasterio.open(pot_g) as P:
            a = A.read(1).astype("float64"); p = P.read(1).astype("float64"); prof = P.profile
        p = np.where(np.isfinite(a) & np.isfinite(p), np.maximum(a, 0) + np.maximum(p, 0), p)
        with rasterio.open(pot_g, "w", **prof) as d:
            d.write(p.astype("float32"), 1)

    # 2. weights (nonneg) + flow accumulation
    print("[accumulate] flow_accumulation_d8 on conditioned network")
    avo_w = nonneg_weight(avo_g, os.path.join(work, "avo_w.tif"))
    pot_w = nonneg_weight(pot_g, os.path.join(work, "pot_w.tif"))
    acc_avo = os.path.join(work, "acc_avo.tif"); acc_pot = os.path.join(work, "acc_pot.tif")
    routing.flow_accumulation_d8((fd, 1), acc_avo, weight_raster_path_band=(avo_w, 1))
    routing.flow_accumulation_d8((fd, 1), acc_pot, weight_raster_path_band=(pot_w, 1))

    # 3. read accumulated totals AND the local weights that went into them
    with rasterio.open(acc_avo) as A, rasterio.open(acc_pot) as P, \
         rasterio.open(avo_w) as AW, rasterio.open(pot_w) as PW:
        na = A.read(1).astype("float64"); nd = P.read(1).astype("float64")
        la = AW.read(1).astype("float64"); lp = PW.read(1).astype("float64")
        prof = A.profile
    la = np.where(np.isfinite(la) & (la > 0), la, 0.0)   # local avoided weight
    lp = np.where(np.isfinite(lp) & (lp > 0), lp, 0.0)   # local potential weight

    # headline (included) share, optional cross-check
    if args.out_incl:
        incl_fine = os.path.join(work, "ups_incl_fine.tif")
        _write_share(na, nd, prof, incl_fine)
        if args.analysis_template:
            resample_to(incl_fine, args.analysis_template, args.out_incl, Resampling.average)
        else:
            os.replace(incl_fine, args.out_incl)
        print(f"[done] wrote INCLUDED share {args.out_incl}")

    # EXCLUDED share: remove the receiving pixel's own contribution
    print("[share] UPS_excl = (acc_avoided - local_avoided) / (acc_potential - local_potential)")
    excl_fine = os.path.join(work, "ups_excl_fine.tif")
    _write_share(na - la, nd - lp, prof, excl_fine)
    if args.analysis_template:
        print("[resample] excluded share -> analysis grid (mean)")
        resample_to(excl_fine, args.analysis_template, args.out, Resampling.average)
    else:
        os.replace(excl_fine, args.out)
    print(f"[done] wrote EXCLUDED share {args.out}")
    print("Next: point the prevention-share step at this raster, rebuild Section B shares, "
          "run value_from_shares in percrop mode, and compare combined to 59.913 B.")


if __name__ == "__main__":
    main()
