"""Linear-probe the extracted AlphaEarth embeddings on every benchmark task and write the results.

    python scripts/baseline_eval/02_linear_probe.py                          # all tasks, both poolings
    python scripts/baseline_eval/02_linear_probe.py --tasks nlcd ofo_trees --pooling disc
    python scripts/baseline_eval/02_linear_probe.py --min-counts 20        # only the ">= 20 per split" class set
    python scripts/baseline_eval/02_linear_probe.py --light --embeddings ... --model forpt   # quick probe (below)

Normal use: name a feature set; its files are found under one features directory (eagle_bench.feature_sets: the
--features-dir argument, else $EAGLE_FEATURES, else datasets/raw/features), and the model name, paths, pooling and
excluded columns come with it. The explicit --points / --embeddings / --naip-clay flags below are for experiments.

    python scripts/baseline_eval/02_linear_probe.py --features forpt                   # alphaearth_center, naip_clay,
    python scripts/baseline_eval/02_linear_probe.py --features lidr_std --light \       # forpt, lidr_std_terrain, lidr_std
        --features-dir ~/eagle_features

Light probe (--light): a quick result on every task while the data and features still change. One fit per task at a
fixed l2 (--l2 for every task; default: probes.light_l2(task) = 1e-2, the middle of the penalties CV picked across
models and tasks, 1e-5..1e2, except small tasks tuned by 14_tune_light_l2.py, e.g. ofo_trees) instead of
3-fold CV over 8 penalties (25 fits), all classes only (min_count 1). Writes
results/light/<model>/ and results/light/summary.md (with --with-location: results/light/<model>+loc/, the three
probes all at the fixed l2), so the full results are untouched. Numbers are lower than the
tuned probe where the task wants a different penalty (small tables like ofo_trees, nlcd, butterflies want a stronger one).

Class-set scenarios (--min-counts, default 20 and 1): a class or species is scored only if it has at least this
many rows in each of train and test. Run on the full tables, 1 = all classes, 20 = the stable ones. Regression
tasks have no class set and run once (min_count blank).

Reads datasets/raw/aef/points/ (from 01_extract_aef.py). Writes, in scripts/baseline_eval/results/<model>/:
    summary.csv     one row per task and pooling: headline metrics, class/species counts, rows used
    per_target.csv  per class (F1), species (AUROC, AP) or regression target (R2, Spearman, RMSE)
    summary.md      the same headline table for reading
Re-use for another embedding: write a points table with the same `key` + embedding columns, or pass your own
matrices to `eagle_bench.probes.evaluate(task, X)`.

Lidar embeddings / features keyed by cookie id (e.g. ForPT, from 04_embed_forpt.py): pass a directory of parquet
shards with an `als_site_id` column; every other numeric column except `n_input` is used as a feature (minus --exclude; NaNs in rows with a cookie are
filled with the train median), and rows of a
task are matched on `task.df.als_site_id` (rows without a cookie count as n_no_embedding):

    python scripts/baseline_eval/02_linear_probe.py --embeddings $BENCH/embeddings/forpt/r50_z --model forpt_r50_z
    python scripts/baseline_eval/02_linear_probe.py --embeddings '$BENCH/embeddings/forpt/r{radius}_z' --model forpt
        ("{radius}" = each task's lidar radius: registry radius capped at 100 m, eagle_bench.tasks.lidar_radius)

Clay v1.5 NAIP embeddings, disc-averaged per point with a radius per task (from 09_fetch_naip_clay.py; the
radius is read from the pooled tables): `--features naip_clay` (or `--naip-clay <dir of <task>.parquet>`).

What a feature set adds beyond location (--with-location)
---------------------------------------------------------
Question: does a feature set carry information beyond where the location is? Scoring it next to the location-only
baseline (06_location_baseline.py) does not answer that: a feature set can beat location simply by encoding
geography more usefully. The direct measure is the gain from adding the features to location,

    gain = score(location + X) - score(location),

with location = the same 192 random Fourier features as the location baseline (eagle_bench.location). With
--with-location, every task gets three probes: location alone, X alone, location + X. Results go to
results/<model>+loc/: summary.csv / per_target.csv / summary.md for the location + X probe (pooling "<...>+loc",
so it appears as its own column in results/summary.md), and gains.csv / gains.md with the three scores, the gain
and its 95% interval, and what location adds beyond X. Design choices:

1. Same rows. Feature sets miss different rows (no cookie, masked pixel, ...), and location has every row. All three
   probes use only the rows where X exists, so they see the same train rows, score the same classes / species and
   the same test rows. Otherwise part of the "gain" would be a difference in which rows were scored.

2. Block scaling of the concatenated features. Every probe standardizes each column to unit variance and uses one
   l2 penalty, l2/2 * ||W||^2, chosen by CV. Concatenating 192 location columns with, say, 1024 image-embedding
   columns would then favour the wider block for two related reasons:
     - a linear model with an l2 penalty is ridge regression on the similarity k(i, j) = sum over columns of
       x_i * x_j; with standardized columns each column adds equally to it, so the 1024-column block would make up
       ~84% of the similarity between two locations just by having more columns;
     - the model can build a given signal from many small weights spread over a wide block, and many small
       weights cost less penalty than a few large ones.
   Fix: after standardizing, multiply every column of a block by 1/sqrt(d_block) (eagle_als.linear_probe
   .block_weights). Each block then has total variance 1 and contributes equally to the similarity. Scaling a
   column by c is the same as dividing its penalty by c^2, so this equals a penalty of l2 * d_block on each block,
   with one l2 still chosen by CV. It equalizes the blocks' scale, not their information: a standard heuristic (the
   same sqrt(d) weighting as group lasso), not an exact correction. The alternative, a separate CV-chosen l2 per
   block, would multiply the fitting cost. The single-block probes (location alone, X alone) are unchanged: a
   uniform weight on all columns is absorbed by the CV choice of l2.

3. Uncertainty. Gains can be small, and test rows close together are not independent. The interval comes from a
   cluster bootstrap: whole 0.25 degree lat/lon cells of test rows (the spatial split's block size) are resampled
   with replacement (500 replicates); the probes are not refitted, only the test set is resampled, and the
   three probes are scored on the same replicates (paired). p_gain_le0 = share of replicates where the gain is <= 0.
   The interval covers test-set sampling, not the randomness of training; small tasks (butterflies, ofo_trees) have
   wide intervals.

Interpretation: with a spatial hold-out, location helps only through regional patterns learned from other blocks,
so a gain beyond location means the features predict differences within a region. SatCLIP is itself a function of
location, so a gain of SatCLIP over location only compares two location encodings; --with-location is meant for
features measured at the site (imagery, lidar).

    python scripts/baseline_eval/02_linear_probe.py --embeddings '$W/features/lidr_stdmetrics/r{radius}' \
        --exclude "^i|^n$|^area$" --model lidr_std_terrain --with-location        # -> results/lidr_std_terrain+loc/
"""

import argparse
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from eagle_bench import aef, feature_sets, location, probes  # noqa: E402
from eagle_bench.tasks import TASKS, lidar_radius, load_task  # noqa: E402

HEADLINE = dict(multiclass=["bal_acc", "macro_f1", "acc", "chance", "n_classes"],
                multilabel=["mean_auroc", "mean_ap", "mean_prevalence", "n_species"],
                regression=["mean_r2", "mean_spearman", "n_targets"])

PRIMARY = dict(multiclass="bal_acc", multilabel="mean_auroc", regression="mean_r2")


def main():
    """Probe every requested task with one feature source (AEF points, cookie-keyed features or NAIP Clay) and write
    summary.csv / per_target.csv / summary.md (and gains.* with --with-location), then refresh the unified summary."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", nargs="*", default=list(TASKS))
    ap.add_argument("--features", default=None, choices=list(feature_sets.FEATURE_SETS),
                    help="feature set to probe; sets --model, the input paths, --pooling and --exclude")
    ap.add_argument("--features-dir", default=None,
                    help="directory holding every feature set (default $EAGLE_FEATURES, else datasets/raw/features)")
    ap.add_argument("--points", default=str(aef.CACHE_DIR / "points"))
    ap.add_argument("--pooling", nargs="*", default=["disc", "center"], choices=["disc", "center"])  # AEF only
    ap.add_argument("--min-counts", nargs="*", type=int, default=[20, 1])
    ap.add_argument("--model", default=None, help="results name (default: --features, else alphaearth)")
    ap.add_argument("--n-jobs", type=int, default=-1)
    ap.add_argument("--embeddings", default=None, help="dir of parquet shards keyed by als_site_id (lidar features)")
    ap.add_argument("--naip-clay", default=None, help="dir of <task>.parquet tables (09_fetch_naip_clay.py)")
    ap.add_argument("--exclude", default=None, help="regex of feature columns to leave out (with --embeddings)")
    ap.add_argument("--with-location", action="store_true",
                    help="also probe location alone and location + features on the same rows; writes results/<model>+loc/ "
                         "(see the docstring)")
    ap.add_argument("--n-boot", type=int, default=500, help="cluster-bootstrap replicates for --with-location")
    ap.add_argument("--light", action="store_true",
                    help="quick probe: one fit at --l2 (no CV), min_count 1 only (combines with --with-location); "
                         "writes results/light/<model>/ (see the docstring)")
    ap.add_argument("--l2", type=float, default=None, help="fixed l2 penalty for every task, no CV (default with --light: probes.light_l2(task))")
    a = ap.parse_args()
    if a.features:
        if a.points != ap.get_default("points") or a.embeddings or a.naip_clay or a.exclude:
            ap.error("--features sets the inputs; drop --points / --embeddings / --naip-clay / --exclude")
        spec = feature_sets.resolve(a.features, a.features_dir)
        key = dict(aef="points", naip_clay="naip_clay", cookie="embeddings")[spec["kind"]]
        setattr(a, key, spec["path"])
        a.exclude = spec.get("exclude")
        if spec["kind"] == "aef":
            a.pooling = [spec["pooling"]]
    a.model = a.model or a.features or "alphaearth"
    if a.light:
        a.min_counts = [1]
    if a.with_location:
        a.model += "+loc"
    out = ROOT / "scripts/baseline_eval/results" / ("light" if a.light else "") / a.model
    out.mkdir(parents=True, exist_ok=True)

    if a.embeddings:
        emb_cache = {}

        def cookie_embeddings(d):
            """Feature table (index als_site_id) of one directory of shards, loaded once."""
            if d not in emb_cache:
                emb = pd.concat([pd.read_parquet(f) for f in sorted(Path(d).glob("*.parquet"))], ignore_index=True)
                emb = emb.drop_duplicates("als_site_id").set_index("als_site_id")
                emb = emb[[c for c in emb.columns if c != "n_input" and pd.api.types.is_numeric_dtype(emb[c])
                           and not (a.exclude and re.search(a.exclude, c))]]
                emb_cache[d] = emb.loc[:, emb.notna().any()]  # all-NaN columns carry nothing
                print(f"[probe] {d}: {len(emb)} cookie embeddings, {emb_cache[d].shape[1]} features", flush=True)
            return emb_cache[d]

        a.pooling = ["cookie"]
    elif a.naip_clay:
        a.pooling = ["naip"]
    else:
        points = aef.load_points(a.points)  # one row per (lat, lon, emb_year) key, columns c00..c63 / d00..d63
        print(f"[probe] {len(points)} extracted points", flush=True)
    summaries, per_target, gains = [], [], []
    for name in a.tasks:
        # Task: .df = locations (lat, lon, emb_year, is_test, als_site_id), .y = targets aligned to .df
        task = load_task(name, clip_years=(2010, 2021)) if a.naip_clay else load_task(name)  # NAIP years 2010-2021
        scenarios = [None] if task.kind == "regression" else a.min_counts
        l2 = a.l2 if a.l2 is not None else (probes.light_l2(name) if a.light else None)
        for pooling, min_count in [(p, m) for p in a.pooling for m in scenarios]:
            if a.embeddings:
                ids = task.df["als_site_id"] if "als_site_id" in task.df else pd.Series(index=task.df.index, dtype=object)
                # "{radius}" in the path = the task's lidar disc radius (registry radius capped at 100 m)
                d = a.embeddings.format(radius=f"{lidar_radius(name):g}")
                pooling = f"cookie_r{lidar_radius(name):g}m" if "{radius}" in a.embeddings else "cookie"
                emb = cookie_embeddings(d)
                X = emb.reindex(ids).to_numpy(np.float32)
                X = impute_train_median(X, ~task.df["is_test"].to_numpy())
            elif a.naip_clay:
                nd = Path(a.naip_clay)
                nd = nd / "pooled" if (nd / "pooled").is_dir() else nd  # a 09_fetch_naip_clay.py --out dir also works
                tab = pd.read_parquet(nd / f"{name}.parquet").drop_duplicates("key").set_index("key")
                pooling = f"naip_r{int(tab['radius'].iloc[0])}m"
                X = tab[[c for c in tab.columns if re.fullmatch(r"e\d{4}", c)]].reindex(aef.point_key(task.df)).to_numpy(np.float32)
            else:
                X = aef.matrix_for(task.df, points, pooling)  # (n_rows, 64), NaN where no embedding
            if a.with_location:
                B = location.rff(task.df["lat"].to_numpy(), task.df["lon"].to_numpy())  # (n_rows, 192) location features
                # -> summary and per-target table of the location + X probe, and the gain dict (scores, CI)
                s, per, g = probes.evaluate_gain(task, X, B, n_jobs=a.n_jobs, min_count=min_count, n_boot=a.n_boot,
                                                 l2=l2)
                pooling += "+loc"
                gains.append(dict(g, pooling=pooling))
                if "gain" in g:
                    print(f"[probe] {name} (min_count={min_count}): location {g['score_base']:.3f}, features "
                          f"{g['score_x']:.3f}, both {g['score_both']:.3f}; gain {g['gain']:+.3f} "
                          f"[{g['gain_lo']:+.3f}, {g['gain_hi']:+.3f}]", flush=True)
                pd.DataFrame(gains).to_csv(out / "gains.csv", index=False)
            else:
                # -> summary dict (headline metrics, row counts) and per-target DataFrame
                s, per = probes.evaluate(task, X, n_jobs=a.n_jobs, min_count=min_count, l2=l2)
            s.update(pooling=pooling, frac_year_clipped=task.meta["frac_year_clipped"], description=task.description)
            per.insert(1, "pooling", pooling)
            per.insert(2, "min_count", min_count)
            summaries.append(s)
            per_target.append(per)
            shown = [k for k in HEADLINE[task.kind] if k in s] + [k for k in s if k.startswith("r2__")]
            print(f"[probe] {name} ({pooling}, min_count={min_count}): " + ", ".join(f"{k}={s[k]:.3f}" for k in shown),
                  flush=True)
            pd.DataFrame(summaries).to_csv(out / "summary.csv", index=False)  # written as we go
            pd.concat(per_target, ignore_index=True).to_csv(out / "per_target.csv", index=False)
    write_markdown(pd.DataFrame(summaries), out / "summary.md", a.model)
    if gains:
        write_gains_markdown(pd.DataFrame(gains), out / "gains.md", a.model)
    from importlib import import_module

    sys.path.insert(0, str(Path(__file__).resolve().parent))  # module name starts with a digit: no plain import
    import_module("07_unified_summary").main(light=a.light)  # rebuilds results/[light/]summary.md over all models


def write_gains_markdown(df, path, model):
    """gains.md: per task, the location / features / both scores and the gain with its bootstrap interval."""
    df = df.assign(gain_ci=[f"[{lo:+.3f}, {hi:+.3f}]" if np.isfinite(lo) else "" for lo, hi in
                            zip(df.get("gain_lo", np.nan), df.get("gain_hi", np.nan))],
                   loc_adds_ci=[f"[{lo:+.3f}, {hi:+.3f}]" if np.isfinite(lo) else "" for lo, hi in
                                zip(df.get("b_adds_lo", np.nan), df.get("b_adds_hi", np.nan))])
    df = df.rename(columns={"score_base": "location", "score_x": "features", "score_both": "location+features",
                            "b_adds": "loc_adds"})
    cols = ["task", "min_count", "metric", "location", "features", "location+features", "gain", "gain_ci", "p_gain_le0",
            "loc_adds", "loc_adds_ci", "n_train", "n_test", "n_test_cells", "n_no_embedding"]
    lines = [f"# {model}: what the features add beyond location", "",
             "Three linear probes per task on the same rows (those with features): location alone (192 random Fourier "
             "features), the features alone, and both (blocks scaled to equal total variance). `gain` = both - location, "
             "with a 95% cluster-bootstrap interval over 0.25-degree cells of test rows; `p_gain_le0` = share of bootstrap "
             "replicates with gain <= 0; `loc_adds` = both - features. Method: docstring of "
             "scripts/baseline_eval/02_linear_probe.py.", "",
             df[[c for c in cols if c in df]].round(3).to_markdown(index=False), ""]
    path.write_text("\n".join(lines))


def impute_train_median(X, is_train):
    """Rows with a cookie but undefined metrics (e.g. lidR zentropy on flat water, terrain without ground points):
    fill each NaN with the median of that column over the task's train rows. Rows with no cookie (all NaN) stay NaN
    and are excluded and counted as n_no_embedding."""
    has = np.isfinite(X).any(1)
    med = np.nanmedian(np.where((has & is_train)[:, None], X, np.nan), axis=0)
    med = np.where(np.isfinite(med), med, 0.0)
    X = X.copy()
    fill = has[:, None] & ~np.isfinite(X)
    X[fill] = np.broadcast_to(med, X.shape)[fill]
    return X


# per-target metric(s) whose min-max range is reported next to the macro-averaged headline score
RANGES = dict(multiclass=[("f1", "f1 range (per class)")],
              multilabel=[("auroc", "auroc range (per species)"), ("ap", "ap range (per species)")],
              regression=[("r2", "r2 range (per target)")])


def per_target_ranges(per, kind):
    """One row per (task, pooling, min_count) with 'lo - hi' strings of the per-target metrics."""
    rows = []
    for key, g in per.groupby(["task", "pooling", "min_count"], dropna=False):
        row = dict(zip(["task", "pooling", "min_count"], key))
        for col, name in RANGES[kind]:
            v = g[col].dropna()
            row[name] = f"{v.min():.2f} - {v.max():.2f}" if len(v) else ""
        rows.append(row)
    return pd.DataFrame(rows)


def write_markdown(df, path, model):
    """summary.md: one table per task kind (headline score, per-target ranges, row counts), plus per-target R2 for
    regression tasks with target groups. Reads per_target.csv next to `path` for the ranges."""
    lines = [f"# {model}: linear probe results", "",
             "Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is "
             "outside the imagery years and uses the nearest available year. `score` is the macro average over "
             "classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species "
             "(AUROC, AP) or per-target (R2) value.", ""]
    per_path = Path(path).parent / "per_target.csv"
    per = pd.read_csv(per_path) if per_path.exists() else None
    for kind, cols in HEADLINE.items():
        sub = df[df["kind"] == kind]
        if sub.empty:
            continue
        sub = sub.assign(score=sub[PRIMARY[kind]])  # task, score lead each table
        group_cols = [c for c in sub.columns if c.startswith("r2__") and sub[c].notna().any()]
        if group_cols:  # tasks with target groups are reported per group and per target, not by the overall mean
            sub.loc[sub[group_cols].notna().any(axis=1), "score"] = np.nan
        lead = ["task", "score"] + (["mean_ap"] if kind == "multilabel" else [])
        range_cols = [n for _, n in RANGES[kind]]
        if per is not None and not per.empty:
            r = per_target_ranges(per[per["task"].isin(sub["task"])], kind)
            sub = sub.merge(r, on=["task", "pooling", "min_count"], how="left") if sub["min_count"].notna().any() \
                else sub.assign(**{c: np.nan for c in range_cols}).drop(columns=range_cols).merge(
                    r.drop(columns="min_count"), on=["task", "pooling"], how="left")
        keep = lead + group_cols + range_cols + ["min_count", "pooling", "n_train", "n_test", "n_no_embedding",
                                                 "frac_year_clipped"] + [c for c in cols if c not in lead]
        lines += [f"## {kind} (score = {PRIMARY[kind]})", "",
                  sub[[c for c in keep if c in sub]].round(3).to_markdown(index=False), ""]
        if group_cols and per is not None and "group" in per:
            g = per[per["group"].notna()]
            lines += ["## regression tasks with target groups: R2 per target (score blank above; the targets measure "
                      "different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)", "",
                      g[["task", "pooling", "group", "target", "r2", "spearman", "rmse", "test_std", "n_train", "n_test"]]
                      .round(3).to_markdown(index=False), ""]
    path.write_text("\n".join(lines))


if __name__ == "__main__":
    main()
