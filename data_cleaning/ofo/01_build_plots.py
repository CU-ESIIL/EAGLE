"""Stage 1: OFO plots -> one 30 m disc per plot at the plot centre, tree metrics inside the disc, 3DEP match.

Survey unit (user decision 2026-11-29): a disc of radius 30 m centred on the plot coordinates, one per plot, so the task
has the same footprint as the lidar and satellite features (registry radius 30). Plots that cannot hold the disc are
dropped; whole-plot footprints may be revisited later.

Inputs (datasets/raw/OFO_trees/, copied by the user 2026-11-28):
  ofo_ground-reference_plots.gpkg   layer ofo_ground-reference_plots_v5: 287 plot polygons + plot metadata
  ofo_ground-reference_trees.gpkg   layer ofo_ground-reference_trees_v5: 64,295 stem-mapped trees
  v9-5_2024-10_FIATreeList.xlsx     FIA species list v9.5 (PLANTS code -> FIA code; FIA code < 300 = softwood)

Plot filters, in order (catalog/filter_counts.csv):
  1. swapped coordinates: plot_lat < -90 means lat and lon were exchanged; swapped back (rows kept, counted)
  2. stem-mapped: >= 90% of the plot's trees have distinct coordinates (OHDS2024 records many trees per point)
  3. disc fits: the 30 m disc at the plot centre lies inside the plot polygon (1 m tolerance, so the 0.29 ha circles
     of VP2022/TNC2023, radius 30.4 m, qualify); outside the polygon nothing was measured
  4. 3DEP product covering the plot (eagle_als.match.match_3dep, nearest collection year)
  5. |collection year - survey year| <= 3 (year-gap counts for N = 0..5 in catalog/year_gap_counts.csv)

Tree cleaning: DBH is in cm; DBH > 500 cm set to NaN (3 trees: 2,296, 894 and 686 cm; the next largest is 272 cm).
Heights > 85 m set to NaN except for redwood / giant sequoia (SESE3, SEGI) (3 trees: 132 m white fir with 25 cm DBH,
101 m sugar pine, 88 m ponderosa/Jeffrey pine; 85 m exceeds the record heights of the other species present).
Shrub growth forms are left out; `tree` and `intermediate` are used.

Metrics per disc (trees whose stem lies within 30 m of the plot centre; disc area 0.2827 ha). Trees >= 25.4 cm DBH only,
because VP2022/TNC2023/FOCAL record nothing smaller (min_dbh 25.0-25.4 cm), so every plot measures the same population:
  live_ba_m2ha, snag_ba_m2ha            basal area of live (live_dead L) / dead (D) trees
  conifer_ba_m2ha, hardwood_ba_m2ha     live basal area by FIA softwood (code < 300) / hardwood group
  qmd_cm                                quadratic mean DBH of live trees (NaN with fewer than 3 such trees)
  large_tree_density_per_ha             live trees with DBH > 75 cm
  live_tree_density_per_ha              live trees
  top_height_m                          mean height of the tallest 100 live trees/ha (28 trees in the disc; all live
                                        trees with a height if fewer), any DBH
Set to NaN when the disc cannot support the metric:
  - DBH metrics: > 10% of the disc's trees lack DBH (FOCAL2020 measured heights only), or plot min_dbh > 25.4
  - live/snag metrics: > 10% of the basal area has no live/dead status (WADNR2023 has none)
  - conifer/hardwood: > 10% of live basal area is of unknown species
  - snag_ba_m2ha: plot did not include snags
  - top_height_m: plot height_measured != 1, or < 90% of the live trees >= 25.4 cm in the disc have a height

Outputs:
  datasets/raw/OFO_trees/derived/plots_disc30.parquet   every plot passing filters 1-3, with metrics and 3DEP match
                                                        (all year gaps; stage 2 applies N = 3)
  datasets/raw/OFO_trees/derived/plots_all.parquet      all 287 plots (fixed coordinates), for pre-training exclusion
  data_cleaning/ofo/catalog/{filter_counts,year_gap_counts,species_groups,crs_check,source_files}.csv

Run from the repo root: pixi run --manifest-path envs/eagle-bench python data_cleaning/ofo/01_build_plots.py
"""
import hashlib
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from eagle_als import crs  # noqa: E402
from eagle_als.fetch import utm_epsg  # noqa: E402
from eagle_als.match import match_3dep  # noqa: E402

RAW = ROOT / "datasets/raw/OFO_trees"
DERIVED = RAW / "derived"
CATALOG = Path(__file__).parent / "catalog"
R = 30.0
TOL = 1.0
DBH_MIN = 25.4
LARGE_DBH = 75.0
TOP_PER_HA = 100
MAX_DBH_CM = 500.0
MAX_HEIGHT_M = 85.0
TALL_SPECIES = {"SESE3", "SEGI"}
MAX_MISSING = 0.10
DISC_HA = np.pi * R**2 / 1e4

# PLANTS codes in the OFO data that the FIA list lacks or maps to another species: True = conifer, False = hardwood.
# PIRA is Pinus radiata in OFO (Cambria2021, Monterey pine) but "bayrumtree" (Pimenta racemosa) in the FIA list.
GROUP_OVERRIDES = {
    "PIRA": True, "PIPJ": True, "AB": True, "PI": True, "PIFL": True, "JUN": True, "UNKNCONIFER or UNCLS": True,
    "NODE3": False,  # tanoak, Notholithocarpus densiflorus
    "ARCPRI": False, "FRACAL": False, "SASC": False, "SALIX": False, "ARCVISM": False, "ARVI4": False, "RHPU": False,
    "CELE": False, "CEAPAL": False, "QUDE": False, "QUEXMO": False, "RHOOCC": False, "RHCR": False, "ARCGLA": False,
    "LONSUB": False, "FRCAC5": False, "QUEV": False, "ARCPUN": False, "FRPU7": False, "CEALEU": False, "AMAL2": False,
    "CERMONG": False, "RHAILI": False, "BEOC": False, "ABMAS": True,  # water birch; Shasta red fir (var.)
}
UNKNOWN_SPECIES = {"UNK or UNCL"}


def species_groups(codes):
    fia = pd.read_excel(RAW / "v9-5_2024-10_FIATreeList.xlsx", dtype={"PLANTS Code": str})
    fia["spcd"] = pd.to_numeric(fia["FIA Code"], errors="coerce")
    lut = fia.drop_duplicates("PLANTS Code").set_index("PLANTS Code")
    rows = []
    for code, n in codes.items():
        if code in UNKNOWN_SPECIES:
            grp, src = None, "unknown"
        elif code in GROUP_OVERRIDES:
            grp, src = GROUP_OVERRIDES[code], "override"
        elif code in lut.index and np.isfinite(lut.at[code, "spcd"]):
            grp, src = bool(lut.at[code, "spcd"] < 300), "FIA code (< 300 = softwood)"
        else:
            raise ValueError(f"species code {code!r} ({n} trees) has no group: add it to GROUP_OVERRIDES")
        name = lut.at[code, "Common Name"] if code in lut.index and src != "override" else ""
        rows.append(dict(species_code=code, n_trees=n, conifer=grp, source=src, fia_common_name=name))
    return pd.DataFrame(rows)


def disc_metrics(t, plot):
    """Metrics of one disc's trees `t` (tree and intermediate growth forms, any status)."""
    out = {"n_trees_disc": len(t)}
    dbh_ok = (t.dbh.isna().mean() <= MAX_MISSING if len(t) else True) and not (plot.min_dbh > DBH_MIN)
    big = t[t.dbh >= DBH_MIN]
    ba = np.pi * (big.dbh / 200) ** 2  # m2 per tree
    unknown_status = ~big.live_dead.isin(["L", "D"])
    status_ok = ba[unknown_status].sum() <= MAX_MISSING * ba.sum() if ba.sum() > 0 else (~unknown_status).all()
    live, dead = big.live_dead == "L", big.live_dead == "D"
    live_ba = ba[live].sum()
    unknown_sp = big.conifer.isna() & live
    sp_ok = ba[unknown_sp].sum() <= MAX_MISSING * live_ba if live_ba > 0 else True
    out.update(
        frac_missing_dbh=t.dbh.isna().mean() if len(t) else 0.0,
        frac_ba_unknown_status=ba[unknown_status].sum() / ba.sum() if ba.sum() > 0 else 0.0,
        frac_live_ba_unknown_species=ba[unknown_sp].sum() / live_ba if live_ba > 0 else 0.0,
    )
    use_live = dbh_ok and status_ok
    out["live_ba_m2ha"] = live_ba / DISC_HA if use_live else np.nan
    out["snag_ba_m2ha"] = ba[dead].sum() / DISC_HA if use_live and plot.includes_snags else np.nan
    out["conifer_ba_m2ha"] = ba[live & (big.conifer == True)].sum() / DISC_HA if use_live and sp_ok else np.nan  # noqa: E712
    out["hardwood_ba_m2ha"] = ba[live & (big.conifer == False)].sum() / DISC_HA if use_live and sp_ok else np.nan  # noqa: E712
    n_live = int(live.sum())
    out["qmd_cm"] = float(np.sqrt((big.dbh[live] ** 2).mean())) if use_live and n_live >= 3 else np.nan
    out["large_tree_density_per_ha"] = (live & (big.dbh > LARGE_DBH)).sum() / DISC_HA if use_live else np.nan
    out["live_tree_density_per_ha"] = n_live / DISC_HA if use_live else np.nan
    # top height: live trees of any DBH with a measured height
    lt = t[(t.live_dead == "L") & t.height.notna()]
    big_live = big[live]
    ht_cov = big_live.height.notna().mean() if len(big_live) else (1.0 if len(lt) else 0.0)
    out["frac_live_big_with_height"] = ht_cov
    k = int(round(TOP_PER_HA * DISC_HA))
    ok = plot.height_measured == 1 and ht_cov >= 1 - MAX_MISSING and len(lt) > 0
    out["top_height_m"] = float(lt.height.nlargest(k).mean()) if ok else np.nan
    return out


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    DERIVED.mkdir(parents=True, exist_ok=True)
    CATALOG.mkdir(exist_ok=True)
    files = sorted(RAW.glob("*.*"))
    pd.DataFrame([dict(file=f.name, bytes=f.stat().st_size, sha256=sha256(f)) for f in files]).to_csv(
        CATALOG / "source_files.csv", index=False)

    plots = gpd.read_file(RAW / "ofo_ground-reference_plots.gpkg")
    trees = gpd.read_file(RAW / "ofo_ground-reference_trees.gpkg")
    assert plots.crs.to_epsg() == 4326 and trees.crs.to_epsg() == 4326
    counts = [("raw plots", len(plots))]

    swapped = plots.plot_lat < -90
    plots.loc[swapped, ["plot_lat", "plot_lon"]] = plots.loc[swapped, ["plot_lon", "plot_lat"]].to_numpy()
    counts.append((f"swapped lat/lon fixed ({int(swapped.sum())} plots, none dropped)", len(plots)))
    plots["year"] = plots.survey_date.astype("int64").astype(str).str[:4].astype(int)
    plots = plots.rename(columns={"plot_lat": "lat", "plot_lon": "lon", "withhold_from_training": "test_split"})
    crs.check_lonlat(plots.lat, plots.lon).to_csv(CATALOG / "crs_check.csv", index=False)
    plots.drop(columns="geometry").to_parquet(DERIVED / "plots_all.parquet", index=False)

    # tree cleaning and species groups
    trees.loc[trees.dbh > MAX_DBH_CM, "dbh"] = np.nan
    trees.loc[(trees.height > MAX_HEIGHT_M) & ~trees.species_code.isin(TALL_SPECIES), "height"] = np.nan
    trees = trees[trees.growth_form.isin(["tree", "intermediate"])].copy()
    groups = species_groups(trees.species_code.value_counts())
    groups.to_csv(CATALOG / "species_groups.csv", index=False)
    trees["conifer"] = trees.species_code.map(dict(zip(groups.species_code, groups.conifer)))

    rows = []
    for _, p in plots.iterrows():
        epsg = utm_epsg(p.lon, p.lat)
        to_utm = Transformer.from_crs("EPSG:4326", f"EPSG:{epsg}", always_xy=True)
        cx, cy = to_utm.transform(p.lon, p.lat)
        poly = shapely.transform(p.geometry, lambda xy: np.c_[to_utm.transform(xy[:, 0], xy[:, 1])]).buffer(0)
        t = trees[trees.plot_id == p.plot_id]
        allt = t
        x, y = to_utm.transform(t.geometry.x.to_numpy(), t.geometry.y.to_numpy())
        d = np.hypot(x - cx, y - cy)
        xy = np.round(np.c_[t.geometry.x, t.geometry.y], 6)
        stem_mapped = len(allt) > 0 and len(np.unique(xy, axis=0)) / len(allt) >= 0.9
        fits = poly.buffer(-(R - TOL)).contains(shapely.Point(cx, cy))
        r = dict(plot_id=p.plot_id, utm_epsg=epsg, stem_mapped=stem_mapped, disc_fits=fits,
                 disc_cover=poly.intersection(shapely.Point(cx, cy).buffer(R, 128)).area / (np.pi * R**2))
        if stem_mapped and fits:
            r.update(disc_metrics(t[d <= R], p))
        rows.append(r)
    m = pd.DataFrame(rows)
    d = plots.drop(columns="geometry").merge(m, on="plot_id")
    d = d[d.stem_mapped]
    counts.append(("stem-mapped (>= 90% distinct tree coordinates)", len(d)))
    d = d[d.disc_fits]
    counts.append((f"{R:g} m disc at the plot centre inside the plot polygon ({TOL:g} m tolerance)", len(d)))

    matched, gaps = match_3dep(d, "lat", "lon", "year", split_col="test_split")
    counts.append(("covered by a 3DEP product", len(matched)))
    counts.append(("|collection year - survey year| <= 3", int((matched.year_diff_AWS <= 3).sum())))
    gaps.to_csv(CATALOG / "year_gap_counts.csv", index=False)
    pd.DataFrame(counts, columns=["step", "n_plots"]).assign(
        dropped=lambda x: (-x.n_plots.diff()).fillna(0).astype(int)).to_csv(CATALOG / "filter_counts.csv", index=False)
    matched.to_parquet(DERIVED / "plots_disc30.parquet", index=False)

    print(pd.read_csv(CATALOG / "filter_counts.csv").to_string(index=False))
    print(gaps.to_string(index=False))
    print(groups.groupby(["source", "conifer"], dropna=False).n_trees.sum().to_string())


if __name__ == "__main__":
    main()
