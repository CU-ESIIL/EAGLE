"""Stage 4: write the evaluation table, the target list, split counts and figures.

Reads datasets/raw/blm_aim/derived/plots_als_covered.parquet (stage 3) and data_cleaning/blm_aim/targets.yaml (the target
decision). Rows: plot visits with |3DEP collection year - survey year| <= 3. Split: `test_split` from stage 3 (whole LMF
primary sampling units, frozen).

Writes datasets/BLM_AIM_eval/:
  blm_aim_eval.parquet      one row per plot visit: ids, lat, lon, year, month, the targets (targets.yaml order), every
                            other kept indicator, plot metadata, test_split, lidar match columns
  targets.csv               the regression targets: column, unit, description, why, n / share of zeros per split
                            (registry `targets`; eagle_bench.tasks reads it)
  blm_aim_split_counts.csv  every indicator: non-null and non-zero rows in train and test
  figures/                  01 map of the split, 02 survey years and year gap, 03 target distributions
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
DERIVED = ROOT / "datasets/raw/blm_aim/derived"
OUT = ROOT / "datasets/BLM_AIM_eval"
MAX_YEAR_DIFF = 3
IDS = ["PrimaryKey", "PlotKey", "DesignPointKey", "SegmentPolygonID"]
META = ["DesignName", "Stratum", "AdminState", "State", "CountyName", "FIPS", "MLRA", "EcologicalSiteId", "EcolSiteName",
        "ownership", "slope_pct", "location_type", "plot_radius_m", "plot_area_m2", "SagebrushShape_All_Predominant",
        "canopy_gap_records", "DateVisited", "Latitude_NAD83", "Longitude_NAD83"]
LIDAR = ["product_name_AWS", "collection_year_AWS", "year_diff_AWS", "signed_year_diff", "als_site_id"]
UNITS = {"_pct": "%", "_cm": "cm", "_n": "count", "_class": "class 1-6"}


def unit(col):
    return next(v for k, v in UNITS.items() if col.endswith(k))


def main():
    (OUT / "figures").mkdir(parents=True, exist_ok=True)
    spec = yaml.safe_load((HERE / "targets.yaml").read_text())["targets"]
    targets = [t["column"] for t in spec]
    d = pd.read_parquet(DERIVED / "plots_als_covered.parquet")
    d = d[d.year_diff_AWS <= MAX_YEAR_DIFF].sort_values(["year", "PrimaryKey"]).reset_index(drop=True)
    indicators = [c for c in d.columns if c.endswith(tuple(UNITS)) and c not in ("slope_pct", "plot_radius_m", "plot_area_m2")]
    missing = [t for t in targets if t not in indicators]
    assert not missing, f"targets.yaml names columns that are not indicators of the table: {missing}"
    cols = IDS + ["lat", "lon", "year", "month"] + targets + [c for c in indicators if c not in targets] + META + \
        ["test_split"] + LIDAR
    d = d[cols]
    d.to_parquet(OUT / "blm_aim_eval.parquet", index=False)

    tr, te = ~d.test_split, d.test_split
    rows = []
    for c in indicators:
        rows.append(dict(column=c, unit=unit(c), is_target=c in targets,
                         n_train=int(d.loc[tr, c].notna().sum()), n_test=int(d.loc[te, c].notna().sum()),
                         n_nonzero_train=int((d.loc[tr, c] > 0).sum()), n_nonzero_test=int((d.loc[te, c] > 0).sum())))
    counts = pd.DataFrame(rows)
    counts.to_csv(OUT / "blm_aim_split_counts.csv", index=False)
    t = pd.DataFrame(spec)
    t.insert(1, "unit", t.column.map(unit))
    t = t.merge(counts.drop(columns=["unit", "is_target"]), on="column")
    t["frac_zero"] = [round(float((d[c] == 0).mean()), 3) for c in t.column]
    t.to_csv(OUT / "targets.csv", index=False)
    print(f"{len(d)} plot visits (train {int(tr.sum())}, test {int(te.sum())}), {d.SegmentPolygonID.nunique()} PSUs, "
          f"{len(indicators)} indicators, {len(targets)} targets")
    print(t[["column", "unit", "n_train", "n_test", "frac_zero"]].to_string(index=False))

    fig, ax = plt.subplots(figsize=(8, 6))
    for flag, c, lab in [(False, "tab:blue", "train"), (True, "tab:orange", "test")]:
        g = d[d.test_split == flag]
        ax.scatter(g.lon, g.lat, s=2, alpha=0.5, color=c, label=f"{lab} ({len(g)} plots)")
    ax.set_title("BLM AIM LMF plots with 3DEP lidar within 3 years: split by primary sampling unit", fontsize=9)
    ax.legend(markerscale=5)
    fig.savefig(OUT / "figures/01_map_split.png", dpi=130, bbox_inches="tight")
    plt.close(fig)

    gaps = pd.read_csv(HERE / "catalog/year_gap_counts.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    pd.crosstab(d.year, d.test_split.map({False: "train", True: "test"}))[["train", "test"]].plot.bar(ax=axes[0], stacked=True)
    axes[0].set_title("plot visits per survey year (eval table)", fontsize=9)
    axes[1].bar(gaps.max_year_diff_N, gaps.n_rows, color="grey")
    axes[1].axvline(MAX_YEAR_DIFF, color="r", ls="--")
    axes[1].set_xlabel("max |3DEP collection year - survey year| (N)")
    axes[1].set_title("plot visits kept for each N (N = 3 used)", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "figures/02_years_and_year_gap.png", dpi=130, bbox_inches="tight")
    plt.close(fig)

    n = len(targets)
    fig, axes = plt.subplots(int(np.ceil(n / 4)), 4, figsize=(14, 2.8 * np.ceil(n / 4)))
    for ax, c in zip(axes.flat, targets):
        ax.hist([d.loc[tr, c].dropna(), d.loc[te, c].dropna()], bins=30, label=["train", "test"], stacked=True)
        ax.set_title(f"{c} ({unit(c)})", fontsize=8)
    for ax in list(axes.flat)[n:]:
        ax.axis("off")
    axes.flat[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "figures/03_target_distributions.png", dpi=110, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
