"""Interactive results page: one self-contained HTML file with the task scores of every model, where each task row
expands into its per-target results (classes, species, regression targets).

    python scripts/baseline_eval/12_results_html.py [--out results/results.html]

Reads results/<model>/{summary,per_target}.csv (full probe) and results/light/<model>/... (light probe), both written
by 02_linear_probe.py, and, for `<model>+loc` runs (--with-location), gains.csv (score of location alone, features alone, both; gain over
location with its cluster-bootstrap interval), shown in the "Gain over location" mode. Embeds them as JSON in one HTML file with no external resources (works offline; commit it
and open it on any device). Also called at the end of 07_unified_summary.py.
"""

import argparse
import json
import math
from pathlib import Path

import pandas as pd

RESULTS = Path(__file__).resolve().parent / "results"
SKIP = {"alphaearth", "naip_clay_nlcd"}  # superseded (AEF disc pooling) / NLCD-only side run
SCORE = {"multiclass": ["bal_acc", "macro_f1", "acc"], "multilabel": ["mean_auroc", "mean_ap"],
         "regression": ["mean_r2", "mean_spearman"]}
TARGET_METRICS = {"multiclass": ["f1"], "multilabel": ["auroc", "ap", "prevalence_test"],
                  "regression": ["r2", "spearman", "rmse", "test_std"]}
INFO = ["n_train", "n_test", "n_no_embedding", "n_dim", "pooling", "l2", "chance", "n_classes", "n_classes_total",
        "n_species", "n_species_total", "n_targets", "test_rows_scored_frac"]
GAIN_COLS = dict(location="score_base", features="score_x", both="score_both", gain="gain", lo="gain_lo", hi="gain_hi",
                 p="p_gain_le0", loc_adds="b_adds", loc_lo="b_adds_lo", loc_hi="b_adds_hi", n_train="n_train",
                 n_test="n_test", cells="n_test_cells", n_no_embedding="n_no_embedding", metric="metric")
MODEL_ORDER = ["alphaearth_center", "naip_clay", "forpt", "lidr_std_terrain", "lidr_std", "satclip_l10", "satclip_l40",
               "location_rff"]


def clean(x, nd=4):
    """JSON-safe scalar: NaN -> None, floats rounded."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    if isinstance(x, float):
        return round(x, nd)
    if hasattr(x, "item"):
        return clean(x.item(), nd)
    return x


def model_key(name):
    base = name.replace("+loc", "")
    return (MODEL_ORDER.index(base) if base in MODEL_ORDER else len(MODEL_ORDER), name)


def view(results):
    """One view (light or full): models, and per task / class-set scenario the summary rows and per-target table."""
    dirs = sorted((d for d in results.iterdir() if d.is_dir() and d.name not in SKIP
                   and (d / "summary.csv").exists()), key=lambda d: model_key(d.name))
    models, tasks = [], {}
    for d in dirs:
        s = pd.read_csv(d / "summary.csv")
        p = pd.read_csv(d / "per_target.csv") if (d / "per_target.csv").exists() else pd.DataFrame()
        if s.empty:
            continue
        m = d.name
        models.append(m)
        s["mc"] = s["min_count"].fillna(0).astype(int) if "min_count" in s else 0
        if not p.empty:
            p["mc"] = p["min_count"].fillna(0).astype(int) if "min_count" in p else 0
        for r in s.to_dict("records"):
            kind = r.get("kind") or "regression"
            t = tasks.setdefault(r["task"], {"kind": kind, "description": clean(r.get("description")), "sc": {}})
            sc = t["sc"].setdefault(str(r["mc"]), {"summary": {}, "targets": {}})
            groups = {k[4:]: clean(v) for k, v in r.items() if k.startswith("r2__") and clean(v) is not None}
            sc["summary"][m] = {"scores": {k: clean(r.get(k)) for k in SCORE[kind] if clean(r.get(k)) is not None},
                                "info": {k: clean(r.get(k)) for k in INFO if clean(r.get(k)) is not None},
                                "groups": groups}
            if p.empty:
                continue
            q = p[(p["task"] == r["task"]) & (p["mc"] == r["mc"])]
            tg = sc["targets"]
            for row in q.to_dict("records"):
                e = tg.setdefault(str(row["target"]), {"group": clean(row.get("group")), "n_test": None, "v": {}})
                nt = clean(row.get("n_test"))
                if nt is not None:
                    e["n_test"] = max(e["n_test"] or 0, nt)
                e["v"][m] = {k: clean(row.get(k)) for k in TARGET_METRICS[kind] if clean(row.get(k)) is not None}
    for t in tasks.values():  # targets as a list (order: group, then name)
        for sc in t["sc"].values():
            sc["targets"] = sorted(({"target": k, **v} for k, v in sc["targets"].items()),
                                   key=lambda e: (str(e["group"] or ""), e["target"]))
    gain_models = []  # gain over location from <model>+loc/gains.csv, keyed by the base model name
    for d in dirs:
        g = d / "gains.csv"
        if not d.name.endswith("+loc") or not g.exists():
            continue
        base = d.name[:-4]
        gdf = pd.read_csv(g)
        if gdf.empty:
            continue
        gain_models.append(base)
        gdf["mc"] = gdf["min_count"].fillna(0).astype(int) if "min_count" in gdf else 0
        for r in gdf.to_dict("records"):
            if r["task"] not in tasks:
                continue
            sc = tasks[r["task"]]["sc"].setdefault(str(r["mc"]), {"summary": {}, "targets": []})
            sc.setdefault("gains", {})[base] = {k: clean(r.get(c)) for k, c in GAIN_COLS.items()}
    kind_order = {"multiclass": 0, "multilabel": 1, "regression": 2}
    order = sorted(tasks, key=lambda k: kind_order.get(tasks[k]["kind"], 3))  # stable: keeps the CSV task order
    return {"models": models, "gain_models": gain_models, "tasks": [{"task": k, **tasks[k]} for k in order]}


def main(out=None):
    data = {"views": {}}
    if (RESULTS / "light").exists():
        data["views"]["light"] = view(RESULTS / "light")
    data["views"]["full"] = view(RESULTS)
    data["score_metrics"], data["target_metrics"] = SCORE, TARGET_METRICS
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    out = Path(out) if out else RESULTS / "results.html"
    out.write_text(TEMPLATE.replace("__DATA__", blob))
    n = {k: len(v["tasks"]) for k, v in data["views"].items()}
    print(f"[html] wrote {out} ({out.stat().st_size / 1e6:.1f} MB; tasks per view {n})")


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Probe results</title>
<style>
:root {
  --bg: #fbfbf9; --panel: #ffffff; --ink: #1d1f22; --muted: #6b7078; --line: #e3e4e0; --soft: #f2f2ee;
  --accent: #1f7a5c; --accent-ink: #0f5a42; --warn: #b4442c; --chip: #eef3f0;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #141618; --panel: #1b1e21; --ink: #e6e7e8; --muted: #9aa0a6; --line: #2d3135; --soft: #22262a;
    --accent: #45b48c; --accent-ink: #7fd8b6; --warn: #e47b62; --chip: #213029;
  }
}
:root[data-theme="dark"] {
  --bg: #141618; --panel: #1b1e21; --ink: #e6e7e8; --muted: #9aa0a6; --line: #2d3135; --soft: #22262a;
  --accent: #45b48c; --accent-ink: #7fd8b6; --warn: #e47b62; --chip: #213029;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink);
  font: 14px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
main { max-width: 1400px; margin: 0 auto; padding: 20px 16px 60px; }
h1 { font-size: 20px; margin: 0 0 4px; }
.sub { color: var(--muted); margin: 0 0 14px; max-width: 900px; }
.bar { display: flex; flex-wrap: wrap; gap: 10px 18px; align-items: center; margin: 10px 0 14px; }
.seg { display: inline-flex; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }
.seg button { border: 0; background: var(--panel); color: var(--ink); padding: 6px 12px; cursor: pointer; font: inherit; }
.seg button + button { border-left: 1px solid var(--line); }
.seg button.on { background: var(--accent); color: #fff; }
.label { color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .04em; margin-right: 6px; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chip { border: 1px solid var(--line); background: var(--panel); color: var(--muted); border-radius: 999px;
  padding: 3px 10px; cursor: pointer; font: inherit; font-size: 12px; }
.chip.on { background: var(--chip); color: var(--ink); border-color: var(--accent); }
.wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; background: var(--panel); }
table { border-collapse: collapse; width: 100%; }
th, td { padding: 6px 10px; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; }
th { position: sticky; top: 0; background: var(--soft); font-weight: 600; font-size: 12px; z-index: 1; }
th:first-child, td:first-child { text-align: left; }
.main > tbody > tr.task { cursor: pointer; }
.main > tbody > tr.task:hover td { background-image: linear-gradient(var(--soft), var(--soft)); background-blend-mode: multiply; }
tr.kind td { background: var(--soft); color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .04em; text-align: left; }
tr.group td { background: transparent; color: var(--muted); font-size: 13px; }
tr.group td:first-child { padding-left: 34px; }
.tw { display: inline-block; width: 16px; color: var(--muted); transition: transform .15s; }
tr.open .tw { transform: rotate(90deg); }
.metric { color: var(--muted); font-size: 12px; }
.num { font-variant-numeric: tabular-nums; }
.best { font-weight: 700; color: var(--accent-ink); }
.neg { color: var(--warn); }
td.detail { padding: 0; background: var(--bg); text-align: left; white-space: normal; }
.dbox { padding: 12px 14px 16px 30px; border-left: 3px solid var(--accent); }
.dbox .desc { color: var(--muted); margin-bottom: 8px; }
.ctl { display: flex; flex-wrap: wrap; gap: 8px 14px; align-items: center; margin: 8px 0; font-size: 13px; }
.ctl input[type=search], .ctl input[type=number], .ctl select { font: inherit; padding: 4px 6px; border-radius: 6px;
  border: 1px solid var(--line); background: var(--panel); color: var(--ink); }
.ctl input[type=number] { width: 70px; }
.inner { border: 1px solid var(--line); border-radius: 8px; overflow: auto; max-height: 70vh; background: var(--panel); }
.inner th { cursor: pointer; user-select: none; }
.inner th .arr { color: var(--accent); }
.inner tfoot td { background: var(--soft); font-weight: 600; position: sticky; bottom: 0; }
.inner td.g { color: var(--muted); text-align: left; }
.info { font-size: 12px; color: var(--muted); margin: 6px 0 2px; }
.info table { width: auto; font-size: 12px; }
.info td, .info th { padding: 3px 8px; }
.more { margin-top: 8px; font: inherit; border: 1px solid var(--line); background: var(--panel); color: var(--ink);
  border-radius: 6px; padding: 4px 10px; cursor: pointer; }
.theme { margin-left: auto; }
.blank { color: var(--line); }
.chart { margin: 4px 0 12px; max-width: 980px; }
.chart svg { width: 100%; height: auto; display: block; overflow: visible; }
.chart .key { font-size: 12px; color: var(--muted); display: flex; flex-wrap: wrap; gap: 4px 16px; margin-bottom: 4px; }
.chart .key svg { width: auto; display: inline; vertical-align: middle; }
.chart text { fill: var(--muted); font-size: 12px; }
.chart text.lab { fill: var(--ink); }
.chart text.grp { fill: var(--ink); font-weight: 600; font-size: 12px; }
.chart text.mean { fill: var(--ink); font-variant-numeric: tabular-nums; }
.ci { display: block; font-size: 11px; color: var(--muted); font-weight: 400; }
td.sig { box-shadow: inset 3px 0 0 var(--accent); }
td.signeg { box-shadow: inset 3px 0 0 var(--warn); }
.tip { position: fixed; pointer-events: none; z-index: 10; background: var(--panel); color: var(--ink);
  border: 1px solid var(--line); border-radius: 6px; padding: 6px 9px; font-size: 12px; box-shadow: 0 4px 14px rgba(0,0,0,.18);
  max-width: 280px; display: none; }
.tip b { font-size: 14px; font-variant-numeric: tabular-nums; }
.tip .m { color: var(--muted); }
</style>
</head>
<body>
<main>
  <h1>Probe results</h1>
  <p class="sub">Linear probes on frozen features, test rows of the spatial hold-out. Click a task to expand its
    per-target results (one-vs-rest F1 per class, AUROC per species, R² per regression target). Cell shading is
    relative within each row; the best visible model is bold.</p>
  <div class="bar">
    <div><span class="label">Probe</span><span class="seg" id="views"></span></div>
    <div id="modebox"><span class="label">Show</span><span class="seg" id="modes"></span></div>
    <div id="mcbox"><span class="label">Classes</span><span class="seg" id="mcs"></span></div>
    <div><span class="label">Metric</span><select id="metricSel" class="seg" style="padding:5px 8px;font:inherit;background:var(--panel);color:var(--ink)"></select></div>
    <div class="seg theme" id="theme"></div>
  </div>
  <div class="bar"><span class="label">Models</span><div class="chips" id="chips"></div></div>
  <div class="wrap"><table class="main" id="main"></table></div>
  <p class="sub" id="note" style="margin-top:12px"></p>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent);
const NOTES = {
  light: 'Light probe: one fit per task at l2 = 1e-2, all classes (min_count 1). Quick and comparable, not final numbers. Columns with +loc = location + features at the same l2; see "Gain over location".',
  full: 'Full probe: l2 chosen by 3-fold CV. "≥20" = classes with at least 20 rows in train and test; "all" = every class (min_count 1). Columns with +loc add location features (gain beyond location). blm_aim and ofo_trees were rebuilt on 2026-11-28/29: models whose full probe predates that show the old targets (hence the mixed target lists).'
};
const GAIN_NOTE = 'Gain over location = score(location + features) − score(location alone), the three probes fitted on the same rows (those with features), each at the probe\'s l2 (light: fixed 1e-2; the two blocks are weighted to equal total variance). Small text: 95% cluster-bootstrap interval over 0.25° cells of test rows (test set resampled, probes not refitted). A coloured bar on the left of a cell = the interval excludes zero. Click a task for location / features / both scores.';
const LABEL = {bal_acc:'bal. acc.', macro_f1:'macro F1', acc:'accuracy', mean_auroc:'mean AUROC', mean_ap:'mean AP',
  mean_r2:'mean R²', mean_spearman:'mean Spearman', f1:'F1', auroc:'AUROC', ap:'AP', prevalence_test:'prevalence',
  r2:'R²', spearman:'Spearman', rmse:'RMSE', test_std:'test SD'};
const HIGHER_BETTER = m => !['rmse','test_std','prevalence_test'].includes(m);
const st = load() || {};
const S = Object.assign({view: D.views.light ? 'light' : 'full', mode: 'scores', mc: '20', metric: 'primary', hidden: {}, open: {}}, st);
function load(){ try { return JSON.parse(localStorage.getItem('probe-results-ui')); } catch(e) { return null; } }
function save(){ try { localStorage.setItem('probe-results-ui', JSON.stringify({view:S.view, mode:S.mode, mc:S.mc, metric:S.metric, hidden:S.hidden, theme:S.theme})); } catch(e) {} }
if (S.theme) document.documentElement.dataset.theme = S.theme;

const el = (tag, attrs={}, ...kids) => { const e = document.createElement(tag);
  for (const [k,v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (v !== undefined && v !== null) e.setAttribute(k, v); }
  for (const k of kids.flat()) if (k !== null && k !== undefined) e.append(k.nodeType ? k : document.createTextNode(k));
  return e; };
const fmt = (x, nd=3) => x === null || x === undefined || Number.isNaN(x) ? '' : (Math.abs(x) >= 1000 ? Math.round(x).toLocaleString() : x.toFixed(nd));

function seg(box, items, cur, set) {
  box.replaceChildren(...items.map(([k, lab]) => el('button', {class: k === cur ? 'on' : '', onclick: () => set(k)}, lab)));
}
function V(){ return D.views[S.view]; }
function visModels(){ return V().models.filter(m => !S.hidden[m]); }
function scen(t){ // class-set scenario for a task: the chosen one if present, else what exists
  const keys = Object.keys(t.sc);
  return t.sc[S.mc] ? S.mc : (t.sc['1'] ? '1' : keys[0]); }
function primary(kind){ return D.score_metrics[kind][0]; }
function scoreMetric(kind){ // 'primary' or 'secondary'
  const ms = D.score_metrics[kind]; return S.metric === 'secondary' && ms[1] ? ms[1] : ms[0]; }

function shade(td, v, lo, hi, hb) {
  if (v === null || v === undefined || hi === lo) return;
  let f = (v - lo) / (hi - lo); if (!hb) f = 1 - f;
  td.style.background = `color-mix(in srgb, var(--accent) ${Math.round(6 + f * 30)}%, transparent)`;
}
function rowCells(tr, vals, models, hb, nd=3) {
  const xs = models.map(m => vals[m]).filter(v => v !== null && v !== undefined);
  const lo = Math.min(...xs), hi = Math.max(...xs), best = hb ? hi : lo;
  for (const m of models) {
    const v = vals[m], td = el('td', {class: 'num'});
    if (v === null || v === undefined) td.append(el('span', {class: 'blank'}, '·'));
    else { td.textContent = fmt(v, nd); if (xs.length > 1 && v === best) td.classList.add('best'); if (v < 0) td.classList.add('neg'); shade(td, v, lo, hi, hb); }
    tr.append(td);
  }
}

function render() {
  const v = V(), models = visModels();
  seg(document.getElementById('views'), Object.keys(D.views).map(k => [k, k === 'light' ? 'Light' : 'Full']), S.view, k => { S.view = k; save(); render(); });
  const hasGain = (v.gain_models || []).length > 0, gainMode = hasGain && S.mode === 'gain';
  document.getElementById('modebox').style.display = hasGain ? '' : 'none';
  seg(document.getElementById('modes'), [['scores','Scores'],['gain','Gain over location']], gainMode ? 'gain' : 'scores', k => { S.mode = k; save(); render(); });
  if (gainMode) return renderGain(v);
  const hasMc = v.tasks.some(t => t.sc['20']);
  document.getElementById('mcbox').style.display = hasMc ? '' : 'none';
  seg(document.getElementById('mcs'), [['20','≥20'],['1','all']], S.mc, k => { S.mc = k; save(); render(); });
  const ms = document.getElementById('metricSel');
  ms.replaceChildren(el('option', {value:'primary'}, 'bal. acc. / AUROC / R²'), el('option', {value:'secondary'}, 'macro F1 / AP / Spearman'));
  ms.value = S.metric; ms.onchange = () => { S.metric = ms.value; save(); render(); };
  seg(document.getElementById('theme'), [['auto','Auto'],['light','Light'],['dark','Dark']], S.theme || 'auto', k => {
    S.theme = k === 'auto' ? undefined : k; if (S.theme) document.documentElement.dataset.theme = S.theme; else delete document.documentElement.dataset.theme; save(); render(); });
  document.getElementById('chips').replaceChildren(...v.models.map(m => el('button', {class: 'chip' + (S.hidden[m] ? '' : ' on'),
    onclick: () => { S.hidden[m] = !S.hidden[m]; save(); render(); }}, m)));
  document.getElementById('note').textContent = NOTES[S.view] || '';

  const tbl = document.getElementById('main');
  const head = el('tr', {}, el('th', {}, 'task'), el('th', {}, 'metric'), el('th', {}, 'n test'), ...models.map(m => el('th', {}, m)));
  const body = el('tbody');
  const KIND = {multiclass: 'Vegetation / land-cover classes (multiclass)', multilabel: 'Species occurrence (multilabel)', regression: 'Field measurements (regression)'};
  let lastKind = null;
  for (const t of v.tasks) {
    if (t.kind !== lastKind) { body.append(el('tr', {class: 'kind'}, el('td', {colspan: 3 + models.length}, KIND[t.kind] || t.kind))); lastKind = t.kind; }
    const sk = scen(t), sc = t.sc[sk], met = scoreMetric(t.kind);
    const key = S.view + '|' + t.task, isOpen = !!S.open[key];
    const nTest = Math.max(...Object.values(sc.summary).map(s => s.info.n_test || 0));
    const tr = el('tr', {class: 'task' + (isOpen ? ' open' : ''), title: t.description || '', onclick: () => { S.open[key] = !S.open[key]; render(); }},
      el('td', {}, el('span', {class: 'tw'}, '▸'), t.task, sk !== S.mc && hasMc && t.kind !== 'regression' ? el('span', {class:'metric'}, ` (${sk === '1' ? 'all' : '≥' + sk})`) : null),
      el('td', {class: 'metric'}, LABEL[met] || met), el('td', {class: 'num metric'}, nTest ? nTest.toLocaleString() : ''));
    rowCells(tr, Object.fromEntries(models.map(m => [m, sc.summary[m] ? sc.summary[m].scores[met] : null])), models, true);
    body.append(tr);
    if (t.kind === 'regression' && S.metric !== 'secondary') { // group means under the task row
      const groups = [...new Set(models.flatMap(m => Object.keys((sc.summary[m] || {groups:{}}).groups)))];
      for (const g of groups) {
        const gr = el('tr', {class: 'group'}, el('td', {}, g), el('td', {class: 'metric'}, 'group R²'), el('td'));
        rowCells(gr, Object.fromEntries(models.map(m => [m, sc.summary[m] ? sc.summary[m].groups[g] ?? null : null])), models, true);
        body.append(gr);
      }
    }
    if (isOpen) body.append(el('tr', {}, el('td', {class: 'detail', colspan: 3 + models.length}, detail(t, sk, models))));
  }
  tbl.replaceChildren(el('thead', {}, head), body);
}

function gscen(t){ const keys = Object.keys(t.sc).filter(k => t.sc[k].gains); if (!keys.length) return null;
  return keys.includes(S.mc) ? S.mc : (keys.includes('1') ? '1' : keys[0]); }
function renderGain(v) {
  const hasMc = v.tasks.some(t => t.sc['20'] && t.sc['20'].gains);
  document.getElementById('mcbox').style.display = hasMc ? '' : 'none';
  seg(document.getElementById('mcs'), [['20','≥20'],['1','all']], S.mc, k => { S.mc = k; save(); render(); });
  const ms = document.getElementById('metricSel');
  ms.replaceChildren(el('option', {value:'primary'}, 'bal. acc. / AUROC / R²')); ms.value = 'primary';
  seg(document.getElementById('theme'), [['auto','Auto'],['light','Light'],['dark','Dark']], S.theme || 'auto', k => {
    S.theme = k === 'auto' ? undefined : k; if (S.theme) document.documentElement.dataset.theme = S.theme; else delete document.documentElement.dataset.theme; save(); render(); });
  document.getElementById('chips').replaceChildren(...v.gain_models.map(m => el('button', {class: 'chip' + (S.hidden[m] ? '' : ' on'),
    onclick: () => { S.hidden[m] = !S.hidden[m]; save(); render(); }}, m)));
  document.getElementById('note').textContent = GAIN_NOTE;
  const models = v.gain_models.filter(m => !S.hidden[m]);
  const head = el('tr', {}, el('th', {}, 'task'), el('th', {}, 'metric'), el('th', {}, 'location alone'), ...models.map(m => el('th', {}, '+ ' + m)));
  const body = el('tbody');
  const KIND = {multiclass: 'Vegetation / land-cover classes (multiclass)', multilabel: 'Species occurrence (multilabel)', regression: 'Field measurements (regression)'};
  let lastKind = null;
  for (const t of v.tasks) {
    const sk = gscen(t); if (!sk) continue;
    const G = t.sc[sk].gains;
    if (t.kind !== lastKind) { body.append(el('tr', {class: 'kind'}, el('td', {colspan: 3 + models.length}, KIND[t.kind] || t.kind))); lastKind = t.kind; }
    const key = 'gain|' + S.view + '|' + t.task, isOpen = !!S.open[key];
    // location-alone score differs a little between feature sets (each uses the rows with that feature set): show the range
    const locs = models.map(m => G[m] && G[m].location).filter(x => x !== null && x !== undefined);
    const locTxt = !locs.length ? '' : (Math.max(...locs) - Math.min(...locs) < 0.0005 ? fmt(locs[0]) : fmt(Math.min(...locs)) + ' – ' + fmt(Math.max(...locs)));
    const met = Object.values(G)[0].metric;
    const tr = el('tr', {class: 'task' + (isOpen ? ' open' : ''), title: t.description || '', onclick: () => { S.open[key] = !S.open[key]; render(); }},
      el('td', {}, el('span', {class: 'tw'}, '▸'), t.task), el('td', {class: 'metric'}, 'Δ ' + (LABEL[met] || met)), el('td', {class: 'num metric'}, locTxt));
    const xs = models.map(m => G[m] && G[m].gain).filter(x => x !== null && x !== undefined);
    const amax = Math.max(1e-9, ...xs.map(Math.abs)), best = Math.max(...xs);
    for (const m of models) {
      const g = G[m], td = el('td', {class: 'num'});
      if (!g || g.gain === null || g.gain === undefined) td.append(el('span', {class: 'blank'}, '·'));
      else {
        td.append((g.gain >= 0 ? '+' : '') + fmt(g.gain));
        if (g.lo !== null && g.lo !== undefined) td.append(el('span', {class: 'ci'}, `[${fmt(g.lo, 2)}, ${fmt(g.hi, 2)}]`));
        if (xs.length > 1 && g.gain === best) td.classList.add('best');
        if (g.gain < 0) td.classList.add('neg');
        if (g.lo > 0) td.classList.add('sig'); else if (g.hi < 0) td.classList.add('signeg');
        const f = Math.abs(g.gain) / amax;
        td.style.background = `color-mix(in srgb, var(${g.gain >= 0 ? '--accent' : '--warn'}) ${Math.round(4 + f * 30)}%, transparent)`;
        td.title = `location ${fmt(g.location)} · features ${fmt(g.features)} · both ${fmt(g.both)}\ngain ${fmt(g.gain)} [${fmt(g.lo)}, ${fmt(g.hi)}], P(gain ≤ 0) = ${fmt(g.p, 2)}\nlocation adds beyond features ${fmt(g.loc_adds)} [${fmt(g.loc_lo)}, ${fmt(g.loc_hi)}]`;
      }
      tr.append(td);
    }
    body.append(tr);
    if (isOpen) body.append(el('tr', {}, el('td', {class: 'detail', colspan: 3 + models.length}, gainDetail(t, G, models, met))));
  }
  document.getElementById('main').replaceChildren(el('thead', {}, head), body);
}
function gainDetail(t, G, models, met) {
  const box = el('div', {class: 'dbox'});
  if (t.description) box.append(el('div', {class: 'desc'}, t.description));
  const ms = models.filter(m => G[m] && G[m].gain !== null && G[m].gain !== undefined);
  // interval plot: one row per feature set, gain and its 95% interval (accent) and what location adds beyond the features (muted)
  const vals = ms.flatMap(m => [G[m].lo, G[m].hi, G[m].loc_lo, G[m].loc_hi, G[m].gain, G[m].loc_adds]).filter(x => x !== null && x !== undefined);
  if (vals.length) {
    let d0 = Math.min(0, ...vals), d1 = Math.max(0, ...vals); const pad = (d1 - d0) * 0.06 || 0.05; d0 -= pad; d1 += pad;
    const W = 900, X0 = 170, X1 = W - 20, ROW = 30, TOP = 6, AX = 24, H = TOP + ms.length * ROW + AX;
    const xs = x => X0 + (x - d0) / (d1 - d0) * (X1 - X0);
    const svg = sv('svg', {viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': `Gain over location in ${LABEL[met] || met} by feature set`});
    const step = niceStep(d1 - d0);
    for (let x = Math.ceil(d0 / step) * step; x <= d1 + 1e-9; x += step) {
      svg.append(sv('line', {x1: xs(x), x2: xs(x), y1: TOP, y2: H - AX, style: 'stroke: var(--line)'}));
      svg.append(sv('text', {x: xs(x), y: H - AX + 16, 'text-anchor': 'middle'}, (x > 1e-9 ? '+' : '') + fmt(x, step < 0.1 ? 2 : 1)));
    }
    svg.append(sv('line', {x1: xs(0), x2: xs(0), y1: TOP, y2: H - AX, style: 'stroke: var(--muted); stroke-dasharray: 3 3'}));
    ms.forEach((m, i) => {
      const g = G[m], cy = TOP + i * ROW + ROW / 2;
      svg.append(sv('text', {class: 'lab', x: 0, y: cy + 4}, m));
      if (g.loc_lo !== null && g.loc_lo !== undefined) {
        svg.append(sv('line', {x1: xs(g.loc_lo), x2: xs(g.loc_hi), y1: cy + 7, y2: cy + 7, style: 'stroke: var(--muted); stroke-width: 2'}));
        svg.append(sv('circle', {cx: xs(g.loc_adds), cy: cy + 7, r: 3, style: 'fill: var(--panel); stroke: var(--muted); stroke-width: 1.5'}));
      }
      const c = g.gain >= 0 ? 'var(--accent)' : 'var(--warn)';
      if (g.lo !== null && g.lo !== undefined) svg.append(sv('line', {x1: xs(g.lo), x2: xs(g.hi), y1: cy - 3, y2: cy - 3, style: `stroke: ${c}; stroke-width: 3`}));
      svg.append(sv('circle', {cx: xs(g.gain), cy: cy - 3, r: 5, style: `fill: ${c}; stroke: var(--panel); stroke-width: 1.5`}));
    });
    const key = el('div', {class: 'key'},
      el('span', {}, sv('svg', {width: 22, height: 12}, sv('line', {x1: 1, x2: 21, y1: 6, y2: 6, style: 'stroke: var(--accent); stroke-width: 3'}), sv('circle', {cx: 11, cy: 6, r: 4, style: 'fill: var(--accent)'})), ' features add beyond location (95% interval)'),
      el('span', {}, sv('svg', {width: 22, height: 12}, sv('line', {x1: 1, x2: 21, y1: 6, y2: 6, style: 'stroke: var(--muted); stroke-width: 2'}), sv('circle', {cx: 11, cy: 6, r: 3, style: 'fill: var(--panel); stroke: var(--muted); stroke-width: 1.5'})), ' location adds beyond features'),
      el('span', {}, 'dashed: no change'));
    box.append(el('div', {class: 'chart'}, key, svg));
  }
  const cols = [['location', 'location alone'], ['features', 'features alone'], ['both', 'location + features'], ['gain', 'gain'], ['ci', '95% interval'],
    ['p', 'P(gain ≤ 0)'], ['loc_adds', 'location adds'], ['n_train', 'n train'], ['n_test', 'n test'], ['cells', 'test cells'], ['n_no_embedding', 'no features']];
  const tb = el('tbody', {}, ...ms.map(m => { const g = G[m];
    return el('tr', {}, el('td', {}, m), ...cols.map(([k]) => el('td', {class: 'num'},
      k === 'ci' ? (g.lo === null || g.lo === undefined ? '' : `[${fmt(g.lo)}, ${fmt(g.hi)}]`) :
      ['n_train', 'n_test', 'cells', 'n_no_embedding'].includes(k) ? (g[k] === null || g[k] === undefined ? '' : Math.round(g[k]).toLocaleString()) :
      ['gain', 'loc_adds'].includes(k) && g[k] !== null && g[k] !== undefined ? (g[k] >= 0 ? '+' : '') + fmt(g[k]) : fmt(g[k], k === 'p' ? 2 : 3)))); }));
  box.append(el('div', {class: 'inner'}, el('table', {}, el('thead', {}, el('tr', {}, el('th', {}, 'feature set (' + (LABEL[met] || met) + ')'), ...cols.map(([, l]) => el('th', {}, l)))), tb)));
  return box;
}

const DS = {}; // per-task detail state: metric, sort, filter
function detail(t, sk, models) {
  const key = S.view + '|' + t.task + '|' + sk, sc = t.sc[sk];
  const tms = D.target_metrics[t.kind];
  const ds = DS[key] || (DS[key] = {metric: tms[0], sort: null, desc: true, q: '', minN: t.kind === 'regression' ? 0 : (sc.targets.length > 30 ? 10 : 0), all: false});
  const box = el('div', {class: 'dbox'});
  if (t.description) box.append(el('div', {class: 'desc'}, t.description));
  // per-model info (pooling, rows, dims)
  const infoKeys = ['pooling', 'n_train', 'n_test', 'n_no_embedding', 'n_dim', 'l2', t.kind === 'multiclass' ? 'n_classes' : (t.kind === 'multilabel' ? 'n_species' : 'n_targets')];
  const it = el('table', {}, el('tr', {}, el('th', {}, ''), ...models.map(m => el('th', {}, m))),
    ...infoKeys.map(k => el('tr', {}, el('td', {}, k.replace(/_/g, ' ')), ...models.map(m => { const x = sc.summary[m] && sc.summary[m].info[k];
      return el('td', {class: 'num'}, x === undefined || x === null ? '' : (typeof x === 'number' ? (k === 'l2' ? String(x) : (Number.isInteger(x) ? x.toLocaleString() : fmt(x))) : x)); }))));
  const det = el('details', {class: 'info'}, el('summary', {}, 'Per-model details (pooling, rows, dimensions)'), it);
  box.append(det);

  const ctl = el('div', {class: 'ctl'});
  const sel = el('select', {onchange: e => { ds.metric = e.target.value; ds.sort = null; redraw(); }}, ...tms.map(m => el('option', {value: m}, LABEL[m] || m)));
  sel.value = ds.metric;
  const q = el('input', {type: 'search', placeholder: 'filter targets…', value: ds.q, oninput: e => { ds.q = e.target.value; redraw(); }});
  const mn = el('input', {type: 'number', min: 0, value: ds.minN, oninput: e => { ds.minN = +e.target.value || 0; redraw(); }});
  const count = el('span', {class: 'metric'});
  ctl.append(el('label', {}, 'per-target metric ', sel), q,
    el('label', {title: 'positive test rows (classes, species) or test rows (regression)'}, 'min n test ', mn), count);
  box.append(ctl);
  const holder = el('div');
  box.append(holder);

  function redraw() {
    const m = ds.metric, hb = HIGHER_BETTER(m);
    let rows = sc.targets.filter(r => (r.n_test ?? 0) >= ds.minN && (!ds.q || (r.target + ' ' + (r.group || '')).toLowerCase().includes(ds.q.toLowerCase())));
    const val = (r, c) => c === 'target' ? r.target : c === 'n_test' ? r.n_test : c === 'group' ? r.group : (r.v[c] ? r.v[c][m] : null);
    if (ds.sort) rows = rows.slice().sort((a, b) => { const x = val(a, ds.sort), y = val(b, ds.sort);
      if (x === null || x === undefined) return 1; if (y === null || y === undefined) return -1;
      const c = typeof x === 'string' ? x.localeCompare(y) : x - y; return ds.desc ? -c : c; });
    const hasGroup = sc.targets.some(r => r.group);
    const cols = [['target', 'target'], ...(hasGroup ? [['group', 'group']] : []), ['n_test', 'n test'], ...models.map(x => [x, x])];
    const th = el('tr', {}, ...cols.map(([c, lab]) => el('th', {onclick: () => { if (ds.sort === c) ds.desc = !ds.desc; else { ds.sort = c; ds.desc = !['target','group'].includes(c); } redraw(); }},
      lab, ds.sort === c ? el('span', {class: 'arr'}, ds.desc ? ' ↓' : ' ↑') : null)));
    const tb = el('tbody'), LIM = 60, shown = ds.all ? rows : rows.slice(0, LIM);
    for (const r of shown) {
      const tr = el('tr', {}, el('td', {}, r.target), ...(hasGroup ? [el('td', {class: 'g'}, r.group || '')] : []), el('td', {class: 'num metric'}, r.n_test === null ? '' : Math.round(r.n_test).toLocaleString()));
      rowCells(tr, Object.fromEntries(models.map(x => [x, r.v[x] ? r.v[x][m] ?? null : null])), models, hb, m === 'rmse' || m === 'test_std' ? 2 : 3);
      tb.append(tr);
    }
    const stat = f => Object.fromEntries(models.map(x => { const a = rows.map(r => r.v[x] && r.v[x][m]).filter(v => v !== null && v !== undefined).sort((p, q) => p - q);
      return [x, a.length ? f(a) : null]; }));
    const q = (a, p) => { const i = (a.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i); return a[lo] + (a[hi] - a[lo]) * (i - lo); };
    const foot = el('tfoot');
    for (const [lab, f] of [['mean (filtered)', a => a.reduce((s, v) => s + v, 0) / a.length], ['median', a => q(a, .5)], ['q10 – q90', null]]) {
      const tr = el('tr', {}, el('td', {colspan: hasGroup ? 3 : 2}, lab));
      if (f) rowCells(tr, stat(f), models, hb);
      else for (const x of models) { const a = rows.map(r => r.v[x] && r.v[x][m]).filter(v => v !== null && v !== undefined).sort((p, q) => p - q);
        tr.append(el('td', {class: 'num metric'}, a.length ? fmt(q(a, .1), 2) + ' – ' + fmt(q(a, .9), 2) : '')); }
      foot.append(tr);
    }
    const inner = el('div', {class: 'inner'}, el('table', {}, el('thead', {}, th), tb, foot));
    const kids = [inner];
    if (rows.length > LIM) kids.push(el('button', {class: 'more', onclick: () => { ds.all = !ds.all; redraw(); }}, ds.all ? 'Show first ' + LIM : `Show all ${rows.length}`));
    holder.replaceChildren(distChart(rows, models, m, hasGroup), ...kids);
    count.textContent = `${rows.length} of ${sc.targets.length} targets`;
  }
  redraw();
  return box;
}
// ---- distribution chart: one row per feature set, one dot per target, box = q25-q75 with median, diamond = mean
const SVGNS = 'http://www.w3.org/2000/svg';
const sv = (tag, attrs={}, ...kids) => { const e = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) if (v !== undefined && v !== null) e.setAttribute(k, v);
  for (const k of kids.flat()) if (k !== null && k !== undefined) e.append(k.nodeType ? k : document.createTextNode(k));
  return e; };
let TIP = null;
function tip(show, x, y, parts) {
  if (!TIP) { TIP = el('div', {class: 'tip'}); document.body.append(TIP); }
  if (!show) { TIP.style.display = 'none'; return; }
  TIP.replaceChildren(...parts); TIP.style.display = 'block';
  const w = TIP.offsetWidth || 200, h = TIP.offsetHeight || 60;
  TIP.style.left = Math.min(x + 14, window.innerWidth - w - 8) + 'px';
  TIP.style.top = (y + 14 + h > window.innerHeight ? y - h - 10 : y + 14) + 'px';
}
const quant = (a, p) => { const i = (a.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i); return a[lo] + (a[hi] - a[lo]) * (i - lo); };
function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return ((h >>> 0) % 1000) / 1000; }
function domainFor(m, vals) {
  const lo = Math.min(...vals), hi = Math.max(...vals);
  if (['f1', 'ap', 'prevalence_test'].includes(m)) return [0, Math.max(0.2, Math.ceil(hi * 10) / 10)];
  if (m === 'auroc') return [Math.min(0.5, Math.floor(lo * 10) / 10), 1];
  if (m === 'r2' || m === 'spearman') return [Math.max(-1, Math.min(0, Math.floor(lo * 10) / 10)), Math.max(0.2, Math.min(1, Math.ceil(hi * 10) / 10))];
  return [0, hi * 1.05 || 1];
}
function niceStep(span) { const raw = span / 6, p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p; return (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * p; }

function distChart(rows, models, m, hasGroup) {
  const hb = HIGHER_BETTER(m);
  const groups = hasGroup ? [...new Set(rows.map(r => r.group || ''))] : [''];
  const allVals = rows.flatMap(r => models.map(x => r.v[x] && r.v[x][m])).filter(v => v !== null && v !== undefined);
  const wrap = el('div', {class: 'chart'});
  if (!allVals.length) return wrap;
  const [d0, d1] = domainFor(m, allVals);
  const W = 900, LW = 170, RW = 64, X0 = LW, X1 = W - RW, ROW = 24, GH = hasGroup ? 22 : 0, TOP = 6, AX = 26;
  const xs = v => X0 + (Math.max(d0, Math.min(d1, v)) - d0) / (d1 - d0) * (X1 - X0);
  const nRows = groups.length * models.length, H = TOP + groups.length * GH + nRows * ROW + AX;
  const svg = sv('svg', {viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': `Distribution of per-target ${LABEL[m] || m} by feature set`});
  // grid + reference line
  const step = niceStep(d1 - d0), ticks = [];
  for (let t = Math.ceil(d0 / step - 1e-9) * step; t <= d1 + 1e-9; t += step) ticks.push(+t.toFixed(6));
  const plotBottom = H - AX;
  for (const t of ticks) {
    svg.append(sv('line', {x1: xs(t), x2: xs(t), y1: TOP, y2: plotBottom, style: 'stroke: var(--line); stroke-width: 1'}));
    svg.append(sv('text', {x: xs(t), y: plotBottom + 16, 'text-anchor': 'middle'}, fmt(t, step < 0.1 ? 2 : 1)));
  }
  const ref = m === 'auroc' ? 0.5 : (m === 'r2' || m === 'spearman') ? 0 : null;
  if (ref !== null && ref >= d0 && ref <= d1)
    svg.append(sv('line', {x1: xs(ref), x2: xs(ref), y1: TOP, y2: plotBottom, style: 'stroke: var(--muted); stroke-width: 1; stroke-dasharray: 3 3'}));
  svg.append(sv('text', {x: X1 + RW, y: plotBottom + 16, 'text-anchor': 'end'}, 'mean'));
  const pts = [];
  let y = TOP;
  for (const g of groups) {
    if (hasGroup) { svg.append(sv('text', {class: 'grp', x: 0, y: y + 15}, g || '(no group)')); y += GH; }
    const gr = rows.filter(r => !hasGroup || (r.group || '') === g);
    for (const x of models) {
      const cy = y + ROW / 2;
      const items = gr.map(r => ({r, v: r.v[x] ? r.v[x][m] : null})).filter(o => o.v !== null && o.v !== undefined);
      svg.append(sv('text', {class: 'lab', x: hasGroup ? 12 : 0, y: cy + 4}, x));
      if (items.length) {
        const a = items.map(o => o.v).sort((p, q) => p - q), mean = a.reduce((s, v) => s + v, 0) / a.length;
        const q1 = quant(a, .25), q3 = quant(a, .75), med = quant(a, .5);
        if (a.length >= 4) {
          svg.append(sv('rect', {x: xs(q1), y: cy - 7, width: Math.max(1, xs(q3) - xs(q1)), height: 14, rx: 3,
            style: 'fill: color-mix(in srgb, var(--accent) 16%, transparent); stroke: var(--accent); stroke-width: 1'}));
          svg.append(sv('line', {x1: xs(med), x2: xs(med), y1: cy - 7, y2: cy + 7, style: 'stroke: var(--accent-ink); stroke-width: 2'}));
        }
        const r0 = a.length > 150 ? 2.2 : 3;
        for (const o of items) {
          const px = xs(o.v), py = cy + (hash(o.r.target) - 0.5) * (a.length > 30 ? 14 : 8), clipped = o.v < d0 || o.v > d1;
          svg.append(sv('circle', {cx: px, cy: py, r: r0, style: clipped ? 'fill: none; stroke: var(--warn); stroke-width: 1.2'
            : `fill: var(--accent); fill-opacity: ${a.length > 150 ? 0.35 : 0.6}`}));
          pts.push({px, py, x, o});
        }
        const mx = xs(mean);
        svg.append(sv('path', {d: `M${mx} ${cy - 6} L${mx + 6} ${cy} L${mx} ${cy + 6} L${mx - 6} ${cy} Z`,
          style: 'fill: var(--ink); stroke: var(--panel); stroke-width: 2'}));
        svg.append(sv('text', {class: 'mean', x: X1 + RW, y: cy + 4, 'text-anchor': 'end'}, fmt(mean, m === 'rmse' || m === 'test_std' ? 1 : 3)));
        pts.push({px: mx, py: cy, x, mean, n: a.length, q1, q3, med});
      }
      y += ROW;
    }
  }
  const hover = el('div');
  svg.addEventListener('pointermove', e => {
    const b = svg.getBoundingClientRect(), k = W / b.width, px = (e.clientX - b.left) * k, py = (e.clientY - b.top) * k;
    let best = null, bd = 14 * k;
    for (const p of pts) { const d = Math.hypot(p.px - px, (p.py - py) * 1.5); if (d < bd) { bd = d; best = p; } }
    if (!best) return tip(false);
    const dec = m === 'rmse' || m === 'test_std' ? 2 : 3;
    if (best.mean !== undefined) tip(true, e.clientX, e.clientY, [el('b', {}, fmt(best.mean, dec)), el('span', {class: 'm'}, ' mean ' + (LABEL[m] || m)),
      el('div', {}, best.x), el('div', {class: 'm'}, `${best.n} targets · median ${fmt(best.med, dec)} · IQR ${fmt(best.q1, 2)}–${fmt(best.q3, 2)}`)]);
    else tip(true, e.clientX, e.clientY, [el('b', {}, fmt(best.o.v, dec)), el('span', {class: 'm'}, ' ' + (LABEL[m] || m)),
      el('div', {}, best.o.r.target), el('div', {class: 'm'}, best.x + (best.o.r.n_test !== null ? ` · n test ${Math.round(best.o.r.n_test).toLocaleString()}` : '')
        + (best.o.v < d0 || best.o.v > d1 ? ' · off scale' : ''))]);
  });
  svg.addEventListener('pointerleave', () => tip(false));
  const key = el('div', {class: 'key'},
    el('span', {}, `Per-target ${LABEL[m] || m}, ${rows.length} targets after filters. `),
    el('span', {}, sv('svg', {width: 12, height: 12}, sv('circle', {cx: 6, cy: 6, r: 3.5, style: 'fill: var(--accent); fill-opacity: .6'})), ' one target'),
    el('span', {}, sv('svg', {width: 20, height: 12}, sv('rect', {x: 1, y: 1, width: 18, height: 10, rx: 2, style: 'fill: color-mix(in srgb, var(--accent) 16%, transparent); stroke: var(--accent)'}), sv('line', {x1: 10, x2: 10, y1: 1, y2: 11, style: 'stroke: var(--accent-ink); stroke-width: 2'})), ' middle 50% and median'),
    el('span', {}, sv('svg', {width: 14, height: 14}, sv('path', {d: 'M7 1 L13 7 L7 13 L1 7 Z', style: 'fill: var(--ink)'})), ' mean'),
    ref !== null ? el('span', {}, `dashed: ${ref === 0.5 ? 'chance (0.5)' : 'zero'}`) : null,
    allVals.some(v => v < d0 || v > d1) ? el('span', {}, sv('svg', {width: 12, height: 12}, sv('circle', {cx: 6, cy: 6, r: 3.5, style: 'fill: none; stroke: var(--warn)'})), ` beyond ${fmt(d0, 1)} (drawn at the edge)`) : null);
  wrap.append(key, svg);
  return wrap;
}
render();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="output path (default results/results.html)")
    main(ap.parse_args().out)
