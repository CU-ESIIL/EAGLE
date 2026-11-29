"""Stage 2: write the OFO evaluation table, target list, split counts, exclusion list and figures.

Reads datasets/raw/OFO_trees/derived/plots_disc30.parquet (stage 1) and data_cleaning/ofo/targets.yaml (the target
decision). Rows: plots whose 30 m disc fits and whose 3DEP collection year is within 3 years of the survey. Split:
`test_split` = OFO's own `withhold_from_training` flag (the provider's split, frozen).

Writes datasets/OFO_trees_eval/:
  ofo_trees_eval.parquet   one row per plot: plot_id, lat, lon, year, targets (targets.yaml order), audit columns, plot
                           metadata, test_split, lidar match columns
  targets.csv              the regression targets with unit, group and train/test counts (registry `targets`)
  ofo_split_counts.csv     rows per project and split, with how many have DBH and height targets
  ofo_all_plots.parquet    all 287 OFO plots (plot_id, lat, lon): pre-training excludes every plot, not only the eval rows
                           (registry `exclude_path`)
  figures/                 01 map of the split, 02 survey years and year gap, 03 target distributions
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
DERIVED = ROOT / "datasets/raw/OFO_trees/derived"
OUT = ROOT / "datasets/OFO_trees_eval"
MAX_YEAR_DIFF = 3
AUDIT = ["n_trees_disc", "frac_missing_dbh", "frac_ba_unknown_status", "frac_live_ba_unknown_species",
         "frac_live_big_with_height", "disc_cover"]
META = ["project_name", "project_id", "contributor_plot_id", "hyperplot_id", "survey_date", "survey_date_approx",
        "plot_shape", "plot_area_ha", "subplots", "min_dbh", "min_ht", "height_measured", "includes_snags",
        "includes_damage", "license_short", "utm_epsg"]
LIDAR = ["product_name_AWS", "collection_year_AWS", "year_diff_AWS", "signed_year_diff", "als_site_id"]
UNITS = {"_m2ha": "m2/ha", "_per_ha": "trees/ha", "_cm": "cm", "_m": "m"}


def unit(col):
    return next(v for k, v in UNITS.items() if col.endswith(k))


def main():
    (OUT / "figures").mkdir(parents=True, exist_ok=True)
    spec = yaml.safe_load((HERE / "targets.yaml").read_text())["targets"]
    targets = [t["column"] for t in spec]
    d = pd.read_parquet(DERIVED / "plots_disc30.parquet")
    missing = [t for t in targets if t not in d]
    assert not missing, f"targets.yaml names columns not in the stage-1 table: {missing}"
    d = d[d.year_diff_AWS <= MAX_YEAR_DIFF]
    d = d[d[targets].notna().any(axis=1)].sort_values("plot_id").reset_index(drop=True)
    assert not d.als_site_id.duplicated().any()
    d = d[["plot_id", "lat", "lon", "year"] + targets + AUDIT + META + ["test_split"] + LIDAR]
    d.to_parquet(OUT / "ofo_trees_eval.parquet", index=False)

    allp = pd.read_parquet(DERIVED / "plots_all.parquet")[["plot_id", "lat", "lon", "year", "project_name"]]
    allp.to_parquet(OUT / "ofo_all_plots.parquet", index=False)

    tr, te = ~d.test_split, d.test_split
    t = pd.DataFrame(spec)
    t.insert(1, "unit", t.column.map(unit))
    t["n_train"] = [int(d.loc[tr, c].notna().sum()) for c in targets]
    t["n_test"] = [int(d.loc[te, c].notna().sum()) for c in targets]
    t["frac_zero"] = [round(float((d[c].dropna() == 0).mean()), 3) for c in targets]
    t.to_csv(OUT / "targets.csv", index=False)

    sc = d.groupby(["project_name", "test_split"]).agg(
        n_plots=("plot_id", "size"), n_dbh_targets=("live_ba_m2ha", "count"), n_top_height=("top_height_m", "count"))
    sc.reset_index().to_csv(OUT / "ofo_split_counts.csv", index=False)
    print(f"{len(d)} plots (train {int(tr.sum())}, test {int(te.sum())}), {d.project_name.nunique()} projects; "
          f"{len(allp)} plots in the exclusion list")
    print(t[["column", "unit", "group", "n_train", "n_test", "frac_zero"]].to_string(index=False))

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.scatter(allp.lon, allp.lat, s=8, color="lightgrey", label=f"other OFO plots ({len(allp) - len(d)})")
    for flag, c, lab in [(False, "tab:blue", "train"), (True, "tab:orange", "test")]:
        g = d[d.test_split == flag]
        ax.scatter(g.lon, g.lat, s=12, color=c, label=f"{lab} ({len(g)} plots)")
    ax.set_title("OFO plots with a 30 m disc and 3DEP within 3 years (OFO's withhold_from_training split)", fontsize=9)
    ax.set_aspect("equal")
    ax.legend()
    fig.savefig(OUT / "figures/01_map_split.png", dpi=130, bbox_inches="tight")
    plt.close(fig)

    gaps = pd.read_csv(HERE / "catalog/year_gap_counts.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    pd.crosstab(d.year, d.test_split.map({False: "train", True: "test"})).reindex(columns=["train", "test"]).plot.bar(
        ax=axes[0], stacked=True)
    axes[0].set_title("plots per survey year (eval table)", fontsize=9)
    axes[1].bar(gaps.max_year_diff_N, gaps.n_rows, color="grey")
    axes[1].axvline(MAX_YEAR_DIFF, color="r", ls="--")
    axes[1].set_xlabel("max |3DEP collection year - survey year| (N)")
    axes[1].set_title("plots kept for each N (N = 3 used)", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "figures/02_years_and_year_gap.png", dpi=130, bbox_inches="tight")
    plt.close(fig)

    n = len(targets)
    fig, axes = plt.subplots(int(np.ceil(n / 4)), 4, figsize=(14, 2.8 * np.ceil(n / 4)))
    for ax, c in zip(axes.flat, targets):
        ax.hist([d.loc[tr, c].dropna(), d.loc[te, c].dropna()], bins=20, label=["train", "test"], stacked=True)
        ax.set_title(f"{c} ({unit(c)})", fontsize=8)
    for ax in list(axes.flat)[n:]:
        ax.axis("off")
    axes.flat[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "figures/03_target_distributions.png", dpi=110, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
