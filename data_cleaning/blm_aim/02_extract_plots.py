"""Stage 2: one row per plot visit from the LMF geodatabase: indicators, WGS84 coordinates, survey year, checks.

Reads datasets/raw/blm_aim/BLM_Natl_AIM_LMF_Public.gdb (stage 1):
  I_Indicators        one row per plot visit (PrimaryKey): the BLM terrestrial core indicators, computed by BLM from the
                      raw field tables; point geometry in NAD83 (EPSG:4269, read from the layer)
  F_POINTCOORDINATES  plot layout (radius 22.86 m circle), target vs field coordinates, whether the plot was moved
  F_POINT             slope, MLRA, ownership
  F_GINTERCEPT        raw canopy-gap intervals (only to check how the GapCover indicators are defined, see below)

Coordinates: the I_Indicators geometry (identical to its Latitude_NAD83 / Longitude_NAD83 columns) is converted from the
CRS stored in the layer to WGS84 with eagle_als.crs.to_wgs84; crs.check_lonlat counts go to catalog/crs_check.csv.
These are the reported (field) plot-centre coordinates (F_POINTCOORDINATES.LocationType is `Field` for 98%, else
`Target` = the design location, used when no field fix was recorded).

Indicator cleaning (no rows are dropped here):
  * columns that are empty or constant (all 0) in the whole table are dropped (e.g. AH_DuffCover, Hgt_Sagebrush_Live_Avg);
    the list goes to catalog/dropped_constant_columns.csv
  * GapCover_*: BLM computes them from the NRI "canopy" gap records (gaps in any plant canopy, annual or perennial,
    >= 1 ft long; checked against F_GINTERCEPT in catalog/gap_definition_check.csv). Plots with NO canopy-gap record have
    GapCover = 0 in I_Indicators, which cannot be told apart from "no gap >= 1 ft" (some of those plots have 0% foliar
    cover, so the zero is a missing value there). Rule: GapCover_* = NaN for plots without canopy-gap records;
    `canopy_gap_records` (bool) keeps the information.
  * derived: GapCover_101_plus = GapCover_101_200 + GapCover_200_plus (share of transect in canopy gaps > 1 m).
  * units go into the column names: cover and gap columns `_pct`, heights `_cm`, species counts `_n`, soil stability
    `_class` (1-6), sagebrush shape counts `_n`. The AIM name stays in front (TotalFoliarCover -> TotalFoliarCover_pct).

Writes datasets/raw/blm_aim/derived/plots.parquet, catalog/crs_check.csv, catalog/gap_definition_check.csv,
catalog/dropped_constant_columns.csv and catalog/indicator_summary.csv (every kept indicator: non-null count, share of
zeros, mean, quantiles).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyogrio

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from eagle_als import crs  # noqa: E402

RAW = ROOT / "datasets/raw/blm_aim"
GDB = RAW / "BLM_Natl_AIM_LMF_Public.gdb"
PFX = "AIM_TerrestrialLMF__"
DERIVED = RAW / "derived"
CAT = Path(__file__).parent / "catalog"
FT = 0.3048
TRANSECT_FT = 2 * 150  # two 150 ft transects per NRI plot
GAP_BINS_CM = {"25_50": (25, 51), "51_100": (51, 101), "101_200": (101, 201), "200_plus": (201, np.inf)}
META = ["PrimaryKey", "PlotKey", "DesignPointKey", "SegmentPolygonID", "DesignName", "Stratum", "AdminState", "State",
        "CountyName", "FIPS", "EcologicalSiteId", "EcolSiteName", "DateVisited", "Latitude_NAD83", "Longitude_NAD83"]


def unit_suffix(c):
    if c.startswith(("AH_", "FH_", "GapCover_")) or c in ("TotalFoliarCover", "BareSoilCover"):
        return "_pct"
    if c.startswith("Hgt_"):
        return "_cm"
    if c.startswith(("NumSpp_", "SagebrushShape_")):
        return "_n"
    if c.startswith("SoilStability_"):
        return "_class"
    raise ValueError(f"no unit rule for indicator {c}")


def read(layer, **kw):
    return pyogrio.read_dataframe(GDB, layer=PFX + layer, **kw)


def gap_check(ind):
    """Recompute the four gap classes from F_GINTERCEPT for each gap type and compare with I_Indicators."""
    g = read("F_GINTERCEPT", read_geometry=False, columns=["PrimaryKey", "GAP_TYPE", "START_GAP", "END_GAP"])
    g["cm"] = (g.END_GAP - g.START_GAP).abs() * FT * 100
    rows = [dict(gap_type="(all)", stat="shortest recorded gap, cm (0.1% quantile)", value=round(g.cm.quantile(0.001), 1))]
    ref = ind.set_index("PrimaryKey")
    for gt in ("canopy", "peren"):
        s = g[g.GAP_TYPE == gt]
        rec = pd.DataFrame({k: s[(s.cm >= lo) & (s.cm < hi)].groupby("PrimaryKey").cm.sum() / (TRANSECT_FT * FT * 100) * 100
                            for k, (lo, hi) in GAP_BINS_CM.items()}).reindex(s.PrimaryKey.unique()).fillna(0)
        m = ref.join(rec, how="inner")
        for k in GAP_BINS_CM:
            rows.append(dict(gap_type=gt, stat=f"GapCover_{k}: r(recomputed, I_Indicators) over {len(m)} plots",
                             value=round(np.corrcoef(m[f"GapCover_{k}"], m[k])[0, 1], 4)))
    return pd.DataFrame(rows), set(g.loc[g.GAP_TYPE == "canopy", "PrimaryKey"])


def main():
    DERIVED.mkdir(parents=True, exist_ok=True)
    CAT.mkdir(exist_ok=True)
    src_crs = crs.source_crs(GDB, layer=PFX + "I_Indicators")
    ind = read("I_Indicators")
    lon, lat = crs.to_wgs84(ind.geometry.x.to_numpy(), ind.geometry.y.to_numpy(), src_crs)
    ind = pd.DataFrame(ind.drop(columns="geometry"))
    ind["lat"], ind["lon"] = lat, lon
    ind["year"] = ind.DateVisited.dt.year.astype(int)
    ind["month"] = ind.DateVisited.dt.month.astype(int)
    print(f"I_Indicators: {len(ind)} plot visits, source CRS {src_crs}, years {ind.year.min()}-{ind.year.max()}")
    assert ind.PrimaryKey.is_unique
    chk = crs.check_lonlat(ind.lat, ind.lon)
    chk.to_csv(CAT / "crs_check.csv", index=False)
    print(chk.to_string(index=False))

    pc = read("F_POINTCOORDINATES", read_geometry=False,
              columns=["PrimaryKey", "LocationType", "plotradius", "plotarea", "PlotMoved"])
    pt = read("F_POINT", read_geometry=False, columns=["PrimaryKey", "SLOPE_PERCENT", "MLRA", "OWN"])
    ind = ind.merge(pc, on="PrimaryKey", how="left").merge(pt, on="PrimaryKey", how="left")
    ind = ind.rename(columns={"plotradius": "plot_radius_m", "plotarea": "plot_area_m2", "SLOPE_PERCENT": "slope_pct",
                              "LocationType": "location_type", "PlotMoved": "plot_moved", "OWN": "ownership"})

    gchk, has_canopy_gaps = gap_check(ind)
    gchk.to_csv(CAT / "gap_definition_check.csv", index=False)
    print(gchk.to_string(index=False))
    gap_cols = [c for c in ind.columns if c.startswith("GapCover_")]
    ind["canopy_gap_records"] = ind.PrimaryKey.isin(has_canopy_gaps)
    zero_no_rec = int((~ind.canopy_gap_records & (ind[gap_cols].sum(axis=1) == 0)).sum())
    print(f"plots without canopy-gap records: {int((~ind.canopy_gap_records).sum())} ({zero_no_rec} with all GapCover = 0); "
          f"their GapCover is set to NaN")
    ind.loc[~ind.canopy_gap_records, gap_cols] = np.nan
    ind["GapCover_101_plus"] = ind["GapCover_101_200"] + ind["GapCover_200_plus"]  # gaps > 1 m (derived, user 2026-11-28)

    indicators = [c for c in ind.columns if c.startswith(("AH_", "FH_", "Hgt_", "GapCover_", "NumSpp_", "SoilStability_",
                                                          "SagebrushShape_")) or c in ("TotalFoliarCover", "BareSoilCover")]
    indicators = [c for c in indicators if c != "SagebrushShape_All_Predominant"]  # categorical, kept as metadata
    num = ind[indicators].apply(pd.to_numeric)
    const = [c for c in indicators if num[c].dropna().nunique() <= 1]
    pd.DataFrame({"column": const, "n_non_null": [int(num[c].notna().sum()) for c in const],
                  "only_value": [num[c].dropna().iloc[0] if num[c].notna().any() else None for c in const]}).to_csv(
        CAT / "dropped_constant_columns.csv", index=False)
    keep = [c for c in indicators if c not in const]
    rename = {c: c + unit_suffix(c) for c in keep}
    out = ind[META + ["lat", "lon", "year", "month", "location_type", "plot_radius_m", "plot_area_m2", "plot_moved",
                      "slope_pct", "MLRA", "ownership", "SagebrushShape_All_Predominant", "canopy_gap_records"]].copy()
    out = pd.concat([out, num[keep].rename(columns=rename)], axis=1)
    out.to_parquet(DERIVED / "plots.parquet", index=False)

    x = out[list(rename.values())]
    summ = pd.DataFrame({"column": x.columns, "source_column": keep, "n_non_null": x.notna().sum().values,
                         "frac_zero": (x == 0).sum().values / x.notna().sum().clip(lower=1).values,
                         "mean": x.mean().values, "p50": x.median().values, "p95": x.quantile(0.95).values,
                         "max": x.max().values}).round(3)
    summ.to_csv(CAT / "indicator_summary.csv", index=False)
    print(f"wrote {len(out)} plot visits, {len(keep)} indicators ({len(const)} empty/constant dropped) -> {DERIVED / 'plots.parquet'}")


if __name__ == "__main__":
    main()
