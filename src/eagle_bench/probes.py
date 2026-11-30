"""Linear probes on frozen embeddings, scored on each task's held-out test rows.

`evaluate(task, X)` fits on the train rows and scores the test rows; X has one row per `task.df` row
(rows with a NaN embedding are left out and counted). Returns (summary dict, per-target DataFrame).

Every probe is the project's single linear-probe implementation, eagle_als.linear_probe: one torch.nn.Linear
layer on standardized features, full-batch L-BFGS, class-balanced, L2 penalty chosen by 3-fold CV on the train
rows (see that module for the exact recipe). One fit per task covers all of its classes / species / targets.

    multiclass   softmax over the scored classes. Only classes with >= MIN_TRAIN train rows and >= MIN_TEST_CLASS
                 test rows are scored/predicted (or >= min_count in both, when min_count is given).
                 Reported: balanced accuracy, macro F1, accuracy, chance (1 / n classes).
    multilabel   one sigmoid output per species. Species with >= min_count positives in train and in test
                 (default 20). Reported: mean AUROC and mean average precision
                 (with mean prevalence as the AP of a random ranking).
    regression   one output per target (rows without a value are masked per target).
                 Per target: R2, Spearman, RMSE on the test rows with a measured value.

min_count sets the class-set scenario, so one full table gives both "all classes" (min_count=1) and
">= 20 per split" (min_count=20) results; None keeps the legacy per-kind defaults. Regression ignores it.

Hyperparameter selection uses only train rows (random folds, so slightly optimistic inside train; the test
split is spatial and untouched).
"""

import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from eagle_als import linear_probe as lp

LIGHT_L2_DEFAULT = 1e-2  # light probe (02_linear_probe.py --light): fixed l2 of every task except those in
LIGHT_L2_FILE = Path(__file__).resolve().parents[2] / "scripts/baseline_eval/light_l2.yaml"  # (14_tune_light_l2.py)


def light_l2(task_name):
    """Fixed l2 of the light probe for a task: the value tuned on train rows by 14_tune_light_l2.py (one value for
    all feature sets, in scripts/baseline_eval/light_l2.yaml) if there is one, else LIGHT_L2_DEFAULT."""
    import yaml

    tuned = (yaml.safe_load(LIGHT_L2_FILE.read_text()) or {}) if LIGHT_L2_FILE.exists() else {}
    return float(tuned.get(task_name, LIGHT_L2_DEFAULT))


MIN_TRAIN = 20  # multiclass: rows per class in train
MIN_TEST_CLASS = 5  # multiclass: rows per class in test


def _fit(X, Y, kind, kw, **extra):
    """fit_select (l2 by CV) unless kw["l2"] fixes the penalty: then a single fit (the --light probe)."""
    kw = dict(kw)
    l2 = kw.pop("l2", None)
    if l2 is None:  # both return a fitted probe with .predict / .scores and the chosen .l2
        return lp.fit_select(X, Y, kind, **extra, **kw)
    kw.pop("seed", None)
    return lp.fit(X, Y, kind, l2, **extra, **kw)


def evaluate(task, X, n_jobs=-1, seed=0, min_count=None, device="auto", col_weight=None, rows=None, return_test=False,
             l2=None):
    """n_jobs: CPU threads for torch (-1 = leave torch's default). col_weight: per-column weights after
    standardization (eagle_als.linear_probe.block_weights). rows: optional bool mask; only these rows (and with a
    finite X) are used. return_test: also return the scored test rows and their predictions (for evaluate_gain).
    l2: fixed penalty, one fit and no CV (quick "light" probe); None = choose it by 3-fold CV (25 fits)."""
    import torch

    if n_jobs and n_jobs > 0:
        torch.set_num_threads(n_jobs)
    X = np.asarray(X, dtype=np.float32)
    ok = np.isfinite(X).all(1) & (True if rows is None else np.asarray(rows, bool))
    tr, te = ok & ~task.df["is_test"].to_numpy(), ok & task.df["is_test"].to_numpy()
    fn = dict(multiclass=_multiclass, multilabel=_multilabel, regression=_regression)[task.kind]
    summary, per, test = fn(task, X, tr, te, dict(seed=seed, device=device, col_weight=col_weight, l2=l2), min_count)
    summary.update(task=task.name, min_count=min_count, kind=task.kind, n_train=int(tr.sum()), n_test=int(te.sum()),
                   n_no_embedding=int((~ok).sum()), n_dim=X.shape[1])
    per.insert(0, "task", task.name)
    return (summary, per, test) if return_test else (summary, per)


def _multiclass(task, X, tr, te, kw, min_count):
    """Softmax probe over the classes with enough train/test rows. Returns (summary, per-class F1 table, test
    predictions as class indices, or None if fewer than 2 classes qualify)."""
    from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score

    y = task.y["label"].to_numpy()
    n_tr, n_te = pd.Series(y[tr]).value_counts(), pd.Series(y[te]).value_counts()
    min_tr, min_te = (MIN_TRAIN, MIN_TEST_CLASS) if min_count is None else (min_count, min_count)
    classes = sorted(c for c in n_tr.index if n_tr[c] >= min_tr and n_te.get(c, 0) >= min_te)
    if len(classes) < 2:
        return dict(n_classes=len(classes)), pd.DataFrame(), None
    tr, te = tr & np.isin(y, classes), te & np.isin(y, classes)
    idx = {c: i for i, c in enumerate(classes)}
    probe = _fit(X[tr], np.array([idx[c] for c in y[tr]]), "multiclass", kw, n_classes=len(classes))
    pred = np.asarray(classes)[probe.predict(X[te])]  # predict -> class index per row
    yte = y[te]
    f1 = f1_score(yte, pred, labels=classes, average=None, zero_division=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        bal = balanced_accuracy_score(yte, pred)
    summary = dict(n_classes=len(classes), n_classes_total=int(len(n_tr)), l2=probe.l2, chance=1 / len(classes),
                   bal_acc=bal, macro_f1=float(f1.mean()), acc=accuracy_score(yte, pred),
                   test_rows_scored_frac=float(te.sum() / max(1, (task.df["is_test"].to_numpy() & np.isfinite(X).all(1)).sum())))
    per = pd.DataFrame({"target": classes, "n_train": [n_tr[c] for c in classes],
                        "n_test": [n_te[c] for c in classes], "f1": f1})
    test = dict(idx=np.where(te)[0], y=np.array([idx[c] for c in yte]), pred=np.array([idx[c] for c in pred]))
    return summary, per, test


def _multilabel(task, X, tr, te, kw, min_count):
    """One sigmoid per species with enough positives (and some negatives) in train and test. Returns (summary,
    per-species AUROC/AP table, test scores, or None if no species qualifies)."""
    from sklearn.metrics import average_precision_score, roc_auc_score

    Y = task.y.to_numpy().astype(float)
    min_tr = min_te = 20 if min_count is None else min_count
    pos_tr, pos_te = Y[tr].sum(0), Y[te].sum(0)
    keep = np.where((pos_tr >= min_tr) & (pos_te >= min_te) & (pos_tr < tr.sum()) & (pos_te < te.sum()))[0]
    if len(keep) == 0:
        return dict(n_species=0), pd.DataFrame(), None
    Ytr, Yte = Y[tr][:, keep], Y[te][:, keep]
    probe = _fit(X[tr], Ytr, "multilabel", kw)
    s = probe.scores(X[te])  # (n_test, n_species) logits; AUROC/AP only need the ranking
    auc = np.array([roc_auc_score(Yte[:, j], s[:, j]) for j in range(len(keep))])
    ap = np.array([average_precision_score(Yte[:, j], s[:, j]) for j in range(len(keep))])
    prev = Yte.mean(0)
    summary = dict(n_species=len(keep), n_species_total=Y.shape[1], l2=probe.l2, mean_auroc=float(auc.mean()),
                   mean_ap=float(ap.mean()), mean_prevalence=float(prev.mean()))
    per = pd.DataFrame({"target": task.y.columns[keep], "n_train": pos_tr[keep], "n_test": pos_te[keep],
                        "auroc": auc, "ap": ap, "prevalence_test": prev})
    return summary, per, dict(idx=np.where(te)[0], y=Yte, pred=s)


def _regression(task, X, tr, te, kw, min_count):
    """One output per target with >= 10 train and >= 5 test values (min_count is ignored). Returns (summary,
    per-target R2/Spearman/RMSE table, test predictions, or None if no target qualifies)."""
    from scipy.stats import spearmanr

    Y = task.y.to_numpy(float)
    known = np.isfinite(Y)
    cols = [j for j in range(Y.shape[1]) if (tr & known[:, j]).sum() >= 10 and (te & known[:, j]).sum() >= 5]
    if not cols:
        return dict(n_targets=0), pd.DataFrame(), None
    Y = Y[:, cols]
    probe = _fit(X[tr], Y[tr], "regression", kw)
    P = probe.scores(X[te])  # (n_test, n_targets) predictions in the original target units
    rows = []
    for k, j in enumerate(cols):
        m = np.isfinite(Y[te][:, k])
        y, p = Y[te][m, k], P[m, k]
        rows.append(dict(target=task.y.columns[j], n_train=int((tr & known[:, j]).sum()), n_test=int(m.sum()),
                         l2=probe.l2, r2=1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum(),
                         spearman=spearmanr(y, p)[0], rmse=float(np.sqrt(np.mean((y - p) ** 2))),
                         test_std=float(y.std())))
    per = pd.DataFrame(rows)
    summary = dict(n_targets=len(per), l2=probe.l2, mean_r2=float(per["r2"].mean()),
                   mean_spearman=float(per["spearman"].mean()))
    groups = task.meta.get("target_groups") or {}
    if groups:  # targets of different kinds: report mean R2 per group (r2__<group>), not only the overall mean
        per.insert(1, "group", per["target"].map(groups))
        summary.update({f"r2__{g}": float(v) for g, v in per.groupby("group", sort=False)["r2"].mean().items()})
    return summary, per, dict(idx=np.where(te)[0], y=Y[te], pred=P)


# ---- gain of a feature set over base features (e.g. location), with a cluster bootstrap ---------------------------

def evaluate_gain(task, X, B, n_jobs=-1, seed=0, min_count=None, device="auto", n_boot=500, block_deg=0.25, l2=None):
    """What feature set X adds beyond base features B (e.g. location RFF): three probes on identical rows.

        base  B alone           both  [B, X], blocks weighted 1/sqrt(width) (linear_probe.block_weights)
        x     X alone

    All three use the rows where both X and B are finite, so the same train rows, the same scored classes / species
    and the same test rows; their scores differ only by the features. Uncertainty: cluster bootstrap over the test
    rows, resampling whole block_deg x block_deg lat/lon cells (the spatial split's 0.25 degree blocks), because
    neighbouring test rows are not independent; the probes are not refitted, only the test set is resampled.

    Returns (summary, per_target) of the `both` probe in evaluate's format, and a dict of gains:
        score_base, score_x, score_both            headline metric (bal_acc / mean_auroc / mean_r2)
        gain = both - base, gain_lo, gain_hi       what X adds beyond B, 95% bootstrap interval
        p_gain_le0                                 share of bootstrap replicates with gain <= 0
        b_adds = both - x, b_adds_lo, b_adds_hi    what B adds beyond X
    The bootstrap metrics are computed with weights (row multiplicities), so they match the headline metric on the
    full test set up to AUROC tie handling. l2: fixed penalty for all three probes (light probe); None = CV each.
    """
    X, B = np.asarray(X, np.float32), np.asarray(B, np.float32)
    rows = np.isfinite(X).all(1) & np.isfinite(B).all(1)
    kw = dict(n_jobs=n_jobs, seed=seed, min_count=min_count, device=device, rows=rows, return_test=True, l2=l2)
    s_base, _, t_base = evaluate(task, B, **kw)
    s_x, _, t_x = evaluate(task, X, **kw)
    from eagle_als.linear_probe import block_weights

    w = block_weights(B.shape[1], X.shape[1])
    if l2 is not None:  # fixed l2: no CV to absorb the 1/sqrt(d) scale, which would multiply each block's penalty by
        w = w * np.sqrt(len(w) / 2)  # its width; rescale so total variance = n columns (as unweighted), half per block
    s_both, per_both, t_both = evaluate(task, np.concatenate([B, X], 1), col_weight=w, **kw)
    key = dict(multiclass="bal_acc", multilabel="mean_auroc", regression="mean_r2")[task.kind]
    gain = dict(task=task.name, min_count=min_count, kind=task.kind, metric=key, n_train=s_both["n_train"],
                n_test=s_both["n_test"], n_no_embedding=s_both["n_no_embedding"], dim_base=B.shape[1], dim_x=X.shape[1],
                score_base=s_base.get(key, np.nan), score_x=s_x.get(key, np.nan), score_both=s_both.get(key, np.nan))
    if t_both is None or t_base is None or t_x is None:
        return s_both, per_both, gain
    assert (t_base["idx"] == t_both["idx"]).all() and (t_x["idx"] == t_both["idx"]).all()
    lat, lon = task.df["lat"].to_numpy()[t_both["idx"]], task.df["lon"].to_numpy()[t_both["idx"]]
    cell = pd.factorize(pd.Series(np.floor(lat / block_deg)).astype(int).astype(str) + "_"
                        + pd.Series(np.floor(lon / block_deg)).astype(int).astype(str))[0]
    W = _cluster_bootstrap_weights(cell, n_boot, seed)
    m = dict(base=_weighted_metric(task.kind, t_base, W), x=_weighted_metric(task.kind, t_x, W),
             both=_weighted_metric(task.kind, t_both, W))
    for name, d in [("gain", m["both"] - m["base"]), ("b_adds", m["both"] - m["x"])]:
        point = gain["score_both"] - (gain["score_base"] if name == "gain" else gain["score_x"])
        gain.update({name: point, f"{name}_lo": float(np.nanpercentile(d, 2.5)),
                     f"{name}_hi": float(np.nanpercentile(d, 97.5))})
    gain.update(p_gain_le0=float(np.mean(m["both"] - m["base"] <= 0)), n_test_cells=int(cell.max() + 1), n_boot=n_boot)
    return s_both, per_both, gain


def _cluster_bootstrap_weights(cell, n_boot, seed):
    """(n_boot, n_rows) row multiplicities: each replicate draws as many cells as there are, with replacement."""
    rng = np.random.default_rng(seed)
    k = int(cell.max()) + 1
    counts = np.stack([np.bincount(rng.integers(0, k, k), minlength=k) for _ in range(n_boot)])
    return counts[:, cell].astype(np.float32)


def _weighted_metric(kind, t, W):
    """Headline metric of each bootstrap replicate (rows of W = row weights), vectorized over replicates."""
    y, p = t["y"], t["pred"]
    if kind == "multiclass":  # balanced accuracy = mean recall over the classes present in the replicate
        rec = []
        for c in np.unique(y):
            n_c = W[:, y == c].sum(1)
            rec.append(np.where(n_c > 0, W[:, (y == c) & (p == c)].sum(1) / np.maximum(n_c, 1e-12), np.nan))
        return np.nanmean(np.stack(rec, 1), 1)
    if kind == "multilabel":  # mean AUROC over species; weighted Mann-Whitney statistic per species
        aucs = []
        for j in range(y.shape[1]):
            o = np.argsort(p[:, j], kind="stable")
            pos = y[o, j] > 0
            Wo = W[:, o]
            neg_before = np.cumsum(Wo * ~pos, 1) - Wo * ~pos  # weight of negatives scored below each row
            num = (Wo[:, pos] * neg_before[:, pos]).sum(1)
            den = Wo[:, pos].sum(1) * Wo[:, ~pos].sum(1)
            aucs.append(np.where(den > 0, num / np.maximum(den, 1e-12), np.nan))
        return np.nanmean(np.stack(aucs, 1), 1)
    r2 = []  # regression: mean R2 over targets, each on its measured rows
    for j in range(y.shape[1]):
        m = np.isfinite(y[:, j])
        yj, pj, Wj = y[m, j], p[m, j], W[:, m]
        sw = np.maximum(Wj.sum(1, keepdims=True), 1e-12)
        ybar = (Wj * yj).sum(1, keepdims=True) / sw
        sst = (Wj * (yj - ybar) ** 2).sum(1)
        r2.append(np.where(sst > 0, 1 - (Wj * (yj - pj) ** 2).sum(1) / np.maximum(sst, 1e-12), np.nan))
    return np.nanmean(np.stack(r2, 1), 1)
