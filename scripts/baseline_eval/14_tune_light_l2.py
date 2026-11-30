"""Tune the fixed l2 of the light probe for a task: one value shared by every feature set (and location).

    python scripts/baseline_eval/14_tune_light_l2.py --tasks ofo_trees

The light probe (02_linear_probe.py --light) fits once at a fixed l2 (1e-2 by default). Small tables (ofo_trees:
~80 training plots) want a much stronger penalty: at 1e-2 the 192 location features alone score R2 < 0. This
script picks a per-task l2 from the training rows only (the test rows are never read):

- for each feature set (location RFF, each --features set alone, and location + features with the light probe's
  block weights), the CV score of every l2 in L2_GRID, from 3-fold CV repeated over --seeds shuffles (one 3-fold
  split of ~80 rows is noisy);
- each curve is converted to its shortfall from that curve's best l2 (so every feature set counts equally), and the
  chosen l2 minimizes the mean shortfall across feature sets.

Prints the table of CV scores and writes the choice to scripts/baseline_eval/light_l2.yaml ({task: l2}), which
the light probe reads (eagle_bench.probes.light_l2). --dry-run only prints.
"""

import argparse
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from eagle_als import linear_probe as lp  # noqa: E402
from eagle_bench import aef, feature_sets, location, probes  # noqa: E402
from eagle_bench.tasks import lidar_radius, load_task  # noqa: E402

DEFAULT_SETS = ["alphaearth_center", "naip_clay", "forpt", "lidr_std_terrain", "lidr_std"]


def features(name, task, fdir):
    """(n_rows, d) matrix of feature set `name` for the task's rows (NaN rows = no features), as 02_linear_probe.py."""
    spec = feature_sets.resolve(name, fdir)
    if spec["kind"] == "aef":
        return aef.matrix_for(task.df, aef.load_points(spec["path"]), spec["pooling"])
    if spec["kind"] == "naip_clay":
        tab = pd.read_parquet(Path(spec["path"]) / f"{task.name}.parquet").drop_duplicates("key").set_index("key")
        cols = [c for c in tab.columns if re.fullmatch(r"e\d{4}", c)]
        tn = load_task(task.name, clip_years=(2010, 2021))  # NAIP years 2010-2021, as 02_linear_probe.py (same rows)
        return tab[cols].reindex(aef.point_key(tn.df)).to_numpy(np.float32)
    d = spec["path"].format(radius=f"{lidar_radius(task.name):g}")
    emb = pd.concat([pd.read_parquet(f) for f in sorted(Path(d).glob("*.parquet"))], ignore_index=True)
    emb = emb.drop_duplicates("als_site_id").set_index("als_site_id")
    ex = spec.get("exclude")
    emb = emb[[c for c in emb.columns if c != "n_input" and pd.api.types.is_numeric_dtype(emb[c])
               and not (ex and re.search(ex, c))]]
    emb = emb.loc[:, emb.notna().any()]
    X = emb.reindex(task.df["als_site_id"]).to_numpy(np.float32).copy()
    is_train = ~task.df["is_test"].to_numpy()
    has = np.isfinite(X).any(1)  # fill undefined metrics with the train median (02_linear_probe.impute_train_median)
    med = np.nanmedian(np.where((has & is_train)[:, None], X, np.nan), axis=0)
    med = np.where(np.isfinite(med), med, 0.0)
    fill = has[:, None] & ~np.isfinite(X)
    X[fill] = np.broadcast_to(med, X.shape)[fill]
    return X


def cv_curve(X, Y, kind, seeds, col_weight=None):
    """Mean CV score per l2 in L2_GRID over 3-fold CV repeated for each seed (train rows only)."""
    curves = []
    for s in seeds:
        p = lp.fit_select(X, Y, kind, seed=s, col_weight=col_weight)
        curves.append([p.cv_scores[g] for g in lp.L2_GRID])
    return np.nanmean(curves, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", nargs="+", default=["ofo_trees"])
    ap.add_argument("--features", nargs="*", default=DEFAULT_SETS)
    ap.add_argument("--features-dir", default=None)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--dry-run", action="store_true", help="print the choice, do not write light_l2.yaml")
    a = ap.parse_args()
    for name in a.tasks:
        task = load_task(name)
        if task.kind != "regression":
            print(f"[tune] {name}: only regression tasks are handled here (multiclass needs the label encoding)")
            continue
        tr = ~task.df["is_test"].to_numpy()
        Y = task.y.to_numpy(float)
        B = location.rff(task.df["lat"].to_numpy(), task.df["lon"].to_numpy())
        curves = {}
        for fs in a.features:
            X = features(fs, task, a.features_dir)
            rows = tr & np.isfinite(X).all(1)
            cols = [j for j in range(Y.shape[1]) if np.isfinite(Y[rows, j]).sum() >= 10]
            Yr = Y[rows][:, cols]
            if "location" not in curves:  # location on the first set's rows (all sets cover nearly the same plots)
                curves["location"] = cv_curve(B[rows], Yr, "regression", range(a.seeds))
            curves[fs] = cv_curve(X[rows], Yr, "regression", range(a.seeds))
            w = lp.block_weights(B.shape[1], X.shape[1])
            w = w * np.sqrt(len(w) / 2)  # as probes.evaluate_gain with a fixed l2
            curves[f"location+{fs}"] = cv_curve(np.concatenate([B, X], 1)[rows], Yr, "regression", range(a.seeds), w)
            print(f"[tune] {name} {fs}: {rows.sum()} train rows, best l2 {lp.L2_GRID[int(np.nanargmax(curves[fs]))]:g}",
                  flush=True)
        df = pd.DataFrame(curves, index=[f"{g:g}" for g in lp.L2_GRID]).T
        short = df.max(1).to_numpy()[:, None] - df.to_numpy()
        mean_short = pd.Series(short.mean(0), index=df.columns)
        best = lp.L2_GRID[int(np.argmin(mean_short.to_numpy()))]
        print(f"\n## {name}: CV mean R2 on train rows (3-fold x {a.seeds} seeds), rows = feature set, columns = l2\n")
        print(df.round(3).to_markdown())
        print("\nmean shortfall from each set's best:", " ".join(f"{k}:{v:.3f}" for k, v in mean_short.items()))
        print(f"\n[tune] {name}: chosen l2 = {best:g} (light default {probes.LIGHT_L2_DEFAULT:g})", flush=True)
        if not a.dry_run:
            import yaml

            f = probes.LIGHT_L2_FILE
            tuned = (yaml.safe_load(f.read_text()) or {}) if f.exists() else {}
            tuned[name] = float(best)
            f.write_text("# light-probe l2 per task, tuned on train rows by 14_tune_light_l2.py (others: 1e-2)\n"
                         + yaml.safe_dump(tuned, sort_keys=True))
            print(f"[tune] wrote {f}")


if __name__ == "__main__":
    main()
