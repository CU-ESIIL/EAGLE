"""Per-target report: how the score is spread over the targets (classes, species, regression targets) of each task.

    python scripts/baseline_eval/11_per_target_report.py [--light] [--min-test 10] [--full-max 16]

Reads results/<model>/per_target.csv (written by 02_linear_probe.py) and writes results/per_target.md
(results/light/per_target.md with --light). Per-target metric: F1 for multiclass tasks (one-vs-rest on the test rows),
AUROC for multilabel (occurrence) tasks, R2 for regression. Tasks with <= --full-max targets get one row per target and
one column per model. Tasks with more targets get the distribution of the per-target metric per model (quartiles) and,
per model, the targets with the highest and lowest metric among those with >= --min-test positive test rows (fewer
positives give noisy per-target scores). Also called at the end of 07_unified_summary.py.
"""

import argparse
from pathlib import Path

import pandas as pd

RESULTS = Path(__file__).resolve().parent / "results"
SUPERSEDED = {"alphaearth"}
N_EXAMPLES = 3


def metric_of(p):
    """Per-target metric column for one task's rows (r2 > auroc > f1, whichever is filled)."""
    for m in ("r2", "auroc", "f1"):
        if m in p and p[m].notna().any():
            return m
    return None


def load(results):
    """All models' per_target.csv rows under `results`, with a `model` column ("model" or "model/pooling"), keeping
    one class-set scenario per task (min_count 1 where it exists)."""
    frames = []
    for f in sorted(results.glob("*/per_target.csv")):
        if f.parent.name in SUPERSEDED:
            continue
        d = pd.read_csv(f)
        if d.empty:
            continue
        multi = (d.groupby("task")["pooling"].nunique() > 1).any()  # e.g. AEF disc + centre; NAIP pooling = radius
        d["model"] = [f"{f.parent.name}/{p}" if multi else f.parent.name for p in d["pooling"]]
        frames.append(d)
    if not frames:
        return pd.DataFrame()
    d = pd.concat(frames, ignore_index=True)
    # one class set per task: the all-classes scenario (min_count 1) where there are several
    mc = d["min_count"].fillna(0)
    keep = mc == d.assign(mc=mc).groupby("task")["mc"].transform(lambda s: 1 if (s == 1).any() else s.min())
    return d[keep]


def fmt(x, nd=3):
    """Number with `nd` decimals, "" for NaN."""
    return "" if pd.isna(x) else f"{x:.{nd}f}"


def report(d, min_test=10, full_max=16):
    """Markdown lines, one section per task: a target x model table for tasks with <= full_max targets, else the
    per-model distribution of the per-target metric and its best / worst targets."""
    order = list(dict.fromkeys(d["task"]))
    models = list(dict.fromkeys(d["model"]))
    out = []
    for task in order:
        p = d[d["task"] == task]
        m = metric_of(p)
        if m is None:
            continue
        n_targets = p.groupby("model").size().max()
        out += [f"## {task}", "", f"Per-target metric: **{m}**; {n_targets} targets.", ""]
        if n_targets <= full_max:
            t = p.pivot_table(index="target", columns="model", values=m, aggfunc="first")
            t = t[[c for c in models if c in t.columns]]
            supp = p.groupby("target")["n_test"].max().rename("n_test")
            grp = p.groupby("target")["group"].first() if "group" in p and p["group"].notna().any() else None
            t = pd.concat([supp] + ([grp] if grp is not None else []) + [t], axis=1)
            t = t.sort_values(["group", "target"] if grp is not None else ["target"])
            t["n_test"] = t["n_test"].astype("Int64")
            out += [t.reset_index().round(3).astype(object).where(t.reset_index().notna(), "")
                    .to_markdown(index=False), ""]
            continue
        rows = []
        for model in models:
            q = p[p["model"] == model][m].dropna()
            if q.empty:
                continue
            ok = p[(p["model"] == model) & (p["n_test"] >= min_test)]
            rows.append(dict(model=model, n_targets=len(q), mean=q.mean(), q10=q.quantile(0.1), q25=q.quantile(0.25),
                             median=q.median(), q75=q.quantile(0.75), q90=q.quantile(0.9),
                             **{f"n (n_test >= {min_test})": len(ok), f"mean (n_test >= {min_test})": ok[m].mean()}))
        out += [pd.DataFrame(rows).round(3).to_markdown(index=False), ""]
        out += [f"Highest and lowest {m} per model (targets with >= {min_test} positive test rows; "
                "value, n_test in brackets):", ""]
        ex = []
        for model in models:
            ok = p[(p["model"] == model) & (p["n_test"] >= min_test)].dropna(subset=[m]).sort_values(m)
            if ok.empty:
                continue
            pick = lambda s: "; ".join(f"{r.target} {fmt(getattr(r, m), 2)} ({int(r.n_test)})"  # noqa: E731
                                       for r in s.itertuples())
            ex.append(dict(model=model, highest=pick(ok.iloc[::-1].head(N_EXAMPLES)), lowest=pick(ok.head(N_EXAMPLES))))
        if ex:
            out += [pd.DataFrame(ex).to_markdown(index=False), ""]
    return out


def main(light=False, min_test=10, full_max=16):
    """Write results/[light/]per_target.md."""
    results = RESULTS / "light" if light else RESULTS
    d = load(results)
    if d.empty:
        return
    head = ["# Per-target results", "",
            ("**Light probe** (one fit per task at a fixed l2, all classes, features only); not final numbers. "
             if light else "") +
            "Test rows of the spatial hold-out, all-classes scenario (min_count 1). Multiclass: one-vs-rest F1 per "
            "class; multilabel: AUROC per species; regression: R2 per target. `n_test` = positive (or, for "
            "regression, all) test rows. Task-level scores: `summary.md`.", ""]
    (results / "per_target.md").write_text("\n".join(head + report(d, min_test, full_max)))
    print(f"[per_target] wrote {results / 'per_target.md'} ({d['task'].nunique()} tasks, {d['model'].nunique()} models)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--light", action="store_true")
    ap.add_argument("--min-test", type=int, default=10)
    ap.add_argument("--full-max", type=int, default=16)
    a = ap.parse_args()
    main(a.light, a.min_test, a.full_max)
