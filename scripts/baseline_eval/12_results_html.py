"""Interactive results page: one self-contained HTML file with the task scores of every model, where each task row
expands into its per-target results (classes, species, regression targets).

    python scripts/baseline_eval/12_results_html.py [--out results/results.html]

Reads results/<model>/{summary,per_target}.csv (full probe) and results/light/<model>/... (light probe), both written
by 02_linear_probe.py, and embeds them as JSON in one HTML file with no external resources (works offline; commit it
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
    kind_order = {"multiclass": 0, "multilabel": 1, "regression": 2}
    order = sorted(tasks, key=lambda k: kind_order.get(tasks[k]["kind"], 3))  # stable: keeps the CSV task order
    return {"models": models, "tasks": [{"task": k, **tasks[k]} for k in order]}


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
  light: 'Light probe: one fit per task at l2 = 1e-2, all classes (min_count 1), features only. Quick and comparable, not final numbers.',
  full: 'Full probe: l2 chosen by 3-fold CV. "≥20" = classes with at least 20 rows in train and test; "all" = every class (min_count 1). Columns with +loc add location features (gain beyond location). blm_aim and ofo_trees were rebuilt on 2026-11-28/29: models whose full probe predates that show the old targets (hence the mixed target lists).'
};
const LABEL = {bal_acc:'bal. acc.', macro_f1:'macro F1', acc:'accuracy', mean_auroc:'mean AUROC', mean_ap:'mean AP',
  mean_r2:'mean R²', mean_spearman:'mean Spearman', f1:'F1', auroc:'AUROC', ap:'AP', prevalence_test:'prevalence',
  r2:'R²', spearman:'Spearman', rmse:'RMSE', test_std:'test SD'};
const HIGHER_BETTER = m => !['rmse','test_std','prevalence_test'].includes(m);
const st = load() || {};
const S = Object.assign({view: D.views.light ? 'light' : 'full', mc: '20', metric: 'primary', hidden: {}, open: {}}, st);
function load(){ try { return JSON.parse(localStorage.getItem('probe-results-ui')); } catch(e) { return null; } }
function save(){ try { localStorage.setItem('probe-results-ui', JSON.stringify({view:S.view, mc:S.mc, metric:S.metric, hidden:S.hidden, theme:S.theme})); } catch(e) {} }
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
    holder.replaceChildren(...kids);
    count.textContent = `${rows.length} of ${sc.targets.length} targets`;
  }
  redraw();
  return box;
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
