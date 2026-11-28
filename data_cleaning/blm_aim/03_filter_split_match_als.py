"""Stage 3: filters, the train/test split by LMF primary sampling unit, and the match to 3DEP lidar.

Reads datasets/raw/blm_aim/derived/plots.parquet (stage 2). One row = one plot visit (PrimaryKey).

Filters, in order (counts after each go to catalog/filter_counts.csv):
  1. plot visits in I_Indicators (all of them)
  2. valid coordinates (finite, inside the US; stage 2's crs_check.csv)
  3. coordinates with >= 4 decimals (~10 m or better; a 22.9 m plot needs this). A row is dropped only if BOTH lat and
     lon have < 4 decimals: the source stores 6, and one coordinate ending in 000 happens by chance (~1 in 1,000)
  4. plot not moved from its design location (F_POINTCOORDINATES.PlotMoved; AIM records moved plots, none are)
  5. a 3DEP footprint with a collection year covers the plot (eagle_als.match.match_3dep: nearest collection year)
  6. |collection year - survey year| <= 3 (protocol default; catalog/year_gap_counts.csv has N = 0..5)
No row is dropped for its indicator values: missing indicators stay NaN (the probe skips them per target).

Split (frozen; the rule of the first export, 2026-11): eagle_als.splits.unit_split on SegmentPolygonID, the LMF primary
sampling unit (PSU). A PSU is the first-stage area of the 2-stage design (an NRI segment, typically ~160 acres, drawn at
random; 1-4 rows inside, median 2); whole PSUs go to train or test by a hash of the PSU id, so plots that share a PSU
(close together, same landscape) and revisits of one plot (same DesignPointKey, always the same PSU) are never split.
The hash makes the assignment stable: new survey years add rows without moving old ones.

Writes datasets/raw/blm_aim/derived/plots_als_covered.parquet (every plot covered by 3DEP, any gap, with split, so a
looser year rule can be applied later), catalog/filter_counts.csv and catalog/year_gap_counts.csv (rows for N = 0..5 per
split). Run time ~3 min (one footprint lookup per plot).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from eagle_als.crs import US_BBOX  # noqa: E402
from eagle_als.match import match_3dep  # noqa: E402
from eagle_als.splits import unit_split  # noqa: E402

DERIVED = ROOT / "datasets/raw/blm_aim/derived"
CAT = Path(__file__).parent / "catalog"
MAX_YEAR_DIFF = 3
SPLIT_UNIT = "SegmentPolygonID"


def decimals(x):
    """Number of decimals actually used (trailing zeros ignored), up to 8."""
    x = np.abs(np.asarray(x, dtype=float))
    out = np.full(len(x), 8)
    for k in range(7, -1, -1):
        out[np.isclose(np.round(x, k), x, rtol=0, atol=1e-9)] = k
    return out


def main():
    d = pd.read_parquet(DERIVED / "plots.parquet")
    counts = [("1. plot visits in I_Indicators", len(d))]
    inside = np.zeros(len(d), bool)
    for x0, y0, x1, y1 in US_BBOX:
        inside |= d.lat.between(y0, y1).to_numpy() & d.lon.between(x0, x1).to_numpy()
    d = d[np.isfinite(d.lat) & np.isfinite(d.lon) & inside]
    counts.append(("2. valid coordinates (inside the US)", len(d)))
    d = d[(decimals(d.Latitude_NAD83) >= 4) | (decimals(d.Longitude_NAD83) >= 4)]
    counts.append(("3. coordinates with >= 4 decimals", len(d)))
    d = d[d.plot_moved.eq("NotMoved")]
    counts.append(("4. plot not moved from its design location", len(d)))

    d = d.copy()
    d["test_split"] = unit_split(d, SPLIT_UNIT)
    m, _ = match_3dep(d, "lat", "lon", "year", split_col="test_split")
    counts.append(("5. covered by a 3DEP footprint with a collection year", len(m)))
    m.to_parquet(DERIVED / "plots_als_covered.parquet")
    gaps = pd.DataFrame({"max_year_diff_N": range(6)})
    for col, sel in [("n_rows", slice(None)), ("n_train", ~m.test_split), ("n_test", m.test_split)]:
        sub = m.loc[sel]
        gaps[col] = [int((sub.year_diff_AWS <= n).sum()) for n in gaps.max_year_diff_N]
    gaps["n_psu"] = [m.loc[m.year_diff_AWS <= n, SPLIT_UNIT].nunique() for n in gaps.max_year_diff_N]
    gaps.to_csv(CAT / "year_gap_counts.csv", index=False)
    counts.append((f"6. |3DEP collection year - survey year| <= {MAX_YEAR_DIFF}", int((m.year_diff_AWS <= MAX_YEAR_DIFF).sum())))

    fc = pd.DataFrame(counts, columns=["step", "n_plot_visits"])
    fc["dropped"] = (-fc.n_plot_visits.diff()).fillna(0).astype(int)
    fc.to_csv(CAT / "filter_counts.csv", index=False)
    print(fc.to_string(index=False))
    print(gaps.to_string(index=False))
    e = m[m.year_diff_AWS <= MAX_YEAR_DIFF]
    print(f"N={MAX_YEAR_DIFF}: {len(e)} plot visits, {e[SPLIT_UNIT].nunique()} PSUs, test share {e.test_split.mean():.3f}, "
          f"{e.product_name_AWS.nunique()} lidar products, {e.als_site_id.nunique()} unique als_site_id")


if __name__ == "__main__":
    main()
