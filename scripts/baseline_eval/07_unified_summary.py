"""Unified results table: one row per task and class set, one column per feature type (model).

    python scripts/baseline_eval/07_unified_summary.py [--light]

Reads results/*/summary.csv and writes results/summary.md. Score = bal_acc (multiclass), mean_auroc (multilabel),
mean_r2 (regression). Regression tasks with target groups (blm_aim) are reported as one row per group (mean R2 in the
group) and one per target, not by the overall mean. Also called at the end of 02_linear_probe.py and 06_location_baseline.py.
"""

import sys
from pathlib import Path

import pandas as pd

RESULTS = Path(__file__).resolve().parent / "results"
SUPERSEDED = {"alphaearth"}  # old NLCD-only run (disc + centre); alphaearth_center replaces it
PRIMARY = dict(multiclass="bal_acc", multilabel="mean_auroc", regression="mean_r2")


def expand_target_groups(df, per_path):
    """Regression tasks with target groups (r2__<group> columns, e.g. blm_aim) get one row per group ("task [group]",
    score = mean R2 in the group) and one per target ("task / target", score = R2) instead of the overall-mean row."""
    gcols = [c for c in df.columns if c.startswith("r2__")]
    if not gcols:
        return df
    grouped = df[gcols].notna().any(axis=1)
    per = pd.read_csv(per_path) if per_path.exists() else pd.DataFrame()
    rows = []
    for _, r in df[grouped].iterrows():
        base = dict(kind=r["kind"], pooling=r["pooling"], min_count=r["min_count"])
        rows += [dict(base, task=f"{r['task']} [{c[4:]}]", score=r[c]) for c in gcols if pd.notna(r[c])]
        if "group" in per:
            p = per[(per["task"] == r["task"]) & (per["pooling"] == r["pooling"])]
            rows += [dict(base, task=f"{r['task']} / {t.target}", score=t.r2) for t in p.itertuples()]
    return pd.concat([df[~grouped], pd.DataFrame(rows)], ignore_index=True)


def build(RESULTS=RESULTS):
    """DataFrame with one row per (task, min_count) and one score column per model in RESULTS/*/summary.csv.

    Models with several poolings for a task (AEF disc and centre) get one column per pooling ("model/pooling").
    Rows are ordered by the task order of the first summary, then group rows, then per-target rows.
    """
    cols = {}
    for f in sorted(RESULTS.glob("*/summary.csv")):
        if f.parent.name in SUPERSEDED:
            continue
        df = pd.read_csv(f)
        if df.empty or "kind" not in df:
            continue
        df["score"] = [r[PRIMARY[r["kind"]]] for _, r in df.iterrows()]
        df["min_count"] = df["min_count"].fillna(0).astype(int)  # regression has no class set
        df = expand_target_groups(df, f.parent / "per_target.csv")
        multi = (df.groupby("task")["pooling"].nunique() > 1).any()  # AEF disc + centre; NAIP pooling = radius
        if not multi:
            cols[f.parent.name] = df.set_index(["task", "min_count"])["score"]
            continue
        for pooling, g in df.groupby("pooling"):
            cols[f"{f.parent.name}/{pooling}"] = g.set_index(["task", "min_count"])["score"]
    table = pd.DataFrame(cols)
    kinds = {}
    for f in RESULTS.glob("*/summary.csv"):
        if f.parent.name in SUPERSEDED:
            continue
        d = pd.read_csv(f)
        if "kind" in d:
            kinds.update(dict(zip(d["task"], d["kind"])))
    table.insert(0, "score", [PRIMARY.get(kinds.get(t), "r2") if " " not in t else
                              ("mean r2 (group)" if "[" in t else "r2") for t, _ in table.index])
    table = table.reset_index().rename(columns={"min_count": "min_count (0 = n/a)"})
    order = {t: i for i, t in enumerate(pd.read_csv(next(RESULTS.glob("*/summary.csv")))["task"].unique())}
    rank = lambda t: (order.get(t.split(" ")[0], len(order)), 0 if " " not in t else 1 if "[" in t else 2)  # noqa: E731
    table = table.sort_values(["task", "min_count (0 = n/a)"], key=lambda s: s.map(rank) if s.name == "task" else s,
                              ascending=[True, False])
    return table


def main(light=False):
    """light=True: the quick probes in results/light/ (02_linear_probe.py --light) -> results/light/summary.md."""
    results = RESULTS / "light" if light else RESULTS
    t = build(results)  # (task, min_count) x model score table
    note = (["**Light probe**: one fit per task at a fixed l2 (no CV), all classes (min_count 1), features only. "
             "Quick and comparable across feature types, not final numbers.", ""] if light else [])
    lines = ["# Baseline results: score per task and feature type", ""] + note + [
             "Test rows of the spatial hold-out. `score` names the metric (bal_acc = balanced accuracy, mean_auroc, "
             "mean_r2); `min_count` is the class-set scenario (20 = classes with >= 20 rows in train and test, "
             "1 = all). Blank = not run for that feature type. Per-model detail: `results/<model>/summary.md`; per-target spread: `per_target.md`.", "",
             t.round(3).astype(object).where(t.notna(), "").to_markdown(index=False), ""]
    (results / "summary.md").write_text("\n".join(lines))
    print(f"[summary] wrote {results / 'summary.md'} ({len(t)} rows, {t.shape[1] - 3} feature types)")
    import importlib.util  # per-target report (11_per_target_report.py) next to the summary
    spec = importlib.util.spec_from_file_location("per_target", Path(__file__).with_name("11_per_target_report.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.main(light=light)
    spec = importlib.util.spec_from_file_location("results_html", Path(__file__).with_name("12_results_html.py"))
    mod = importlib.util.module_from_spec(spec)  # interactive page with both views (results/results.html)
    spec.loader.exec_module(mod)
    mod.main()


if __name__ == "__main__":
    main(light="--light" in sys.argv)
