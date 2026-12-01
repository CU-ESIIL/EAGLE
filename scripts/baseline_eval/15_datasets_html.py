"""Dataset overview page: one self-contained HTML file describing every benchmark dataset and its tasks.

    PYTHONPATH=src python scripts/baseline_eval/15_datasets_html.py [--out datasets/overview.html] [--tasks a b ...]

For each registry table (datasets/registry.yaml) that feeds a benchmark task (eagle_bench.tasks), the page shows a map of
the sites (train / test), survey years per split, lidar-match share, radius, CRS status and notes, links to the
dataset's README and figures, and, per task, the targets: class counts (multiclass), species prevalence (multilabel) or
per-target distributions (regression). Everything is computed from the task loaders, so the page shows exactly
what the probes see. Data are embedded as JSON; the only non-embedded content is the dataset figures, linked by relative
path (the page lives in datasets/, next to the dataset folders). Rebuild it whenever a dataset changes and commit it.
"""

import argparse
import json
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd

from eagle_als import registry
from eagle_bench.tasks import DATASETS, REPO_ROOT, TASKS, load_task

OUT = DATASETS / "overview.html"
CONUS = (-2_450_000, 200_000, 2_350_000, 3_250_000)  # EPSG:5070 extent shown on the maps (xmin, ymin, xmax, ymax)
MAP_CELL_M = 4_000  # points are thinned to one per split and 4 km cell
MAX_MAP_POINTS = 6_000
TABLE_TITLES = {  # short display names; the README heading is used as the subtitle
    "nlcd": "NLCD land cover", "lfrdb": "LANDFIRE reference database", "nps_vmi": "NPS Vegetation Mapping Inventory",
    "vegbench": "VegBench", "snapshot_usa": "SnapShot USA", "satbird_winter": "SatBird USA winter",
    "satbird_summer": "SatBird USA summer", "bbs": "Breeding Bird Survey", "butterflies": "Butterfly counts",
    "ofo_trees": "Open Forest Observatory trees", "blm_aim": "BLM AIM rangeland plots",
}


def clean(x, nd=4):
    """JSON-safe scalar: NaN/inf -> None, numpy scalars -> Python, floats rounded to `nd` significant-ish decimals."""
    if hasattr(x, "item"):
        x = x.item()
    if isinstance(x, float):
        if not math.isfinite(x):
            return None
        return round(x, nd)
    return x


def to_albers():
    """pyproj Transformer WGS84 lon/lat -> EPSG:5070 (CONUS Albers, metres)."""
    from pyproj import Transformer
    return Transformer.from_crs("EPSG:4326", "EPSG:5070", always_xy=True)


def us_outline(tr):
    """SVG path (km units, y flipped) of the CONUS outline from Natural Earth low-res (shipped with pyogrio), or ''."""
    try:
        import geopandas as gpd
        import pyogrio
        shp = Path(pyogrio.__file__).parent / "tests/fixtures/naturalearth_lowres/naturalearth_lowres.shp"
        geom = gpd.read_file(shp).query("iso_a3 == 'USA'").geometry.iloc[0]
    except Exception as e:  # outline is decoration only
        print(f"[overview] no US outline ({e})")
        return ""
    parts = []
    for poly in getattr(geom, "geoms", [geom]):
        lon, lat = np.asarray(poly.exterior.coords).T
        if lat.mean() > 50 or lon.mean() < -130:  # Alaska / Hawaii are off the CONUS map
            continue
        x, y = tr.transform(lon, lat)
        pts = " ".join(f"{a / 1000:.0f},{-b / 1000:.0f}" for a, b in zip(x, y))
        parts.append(f"M{pts}Z")
    return "".join(parts)


def map_points(df, tr, seed=0):
    """Thinned site map of a location frame: {'pts': [x_km, y_km, is_test, ...] flat, 'n_outside', 'n_sites'}.

    Points are deduplicated to one per (split, 4 km cell), then subsampled to MAX_MAP_POINTS; sites outside the CONUS
    extent (Alaska, Hawaii, territories) are counted, not drawn."""
    x, y = tr.transform(df["lon"].to_numpy(), df["lat"].to_numpy())
    xmin, ymin, xmax, ymax = CONUS
    inside = (x >= xmin) & (x <= xmax) & (y >= ymin) & (y <= ymax)
    cells = pd.DataFrame({"cx": np.floor(x / MAP_CELL_M), "cy": np.floor(y / MAP_CELL_M),
                          "t": df["is_test"].to_numpy().astype(int), "x": x, "y": y})[inside]
    cells = cells.drop_duplicates(["cx", "cy", "t"])
    if len(cells) > MAX_MAP_POINTS:
        cells = cells.sample(MAX_MAP_POINTS, random_state=seed)
    cells = cells.sort_values("t")  # test drawn on top
    flat = np.column_stack([np.round(cells["x"] / 1000), np.round(-cells["y"] / 1000), cells["t"]]).astype(int).ravel()
    n_sites = df[["lat", "lon"]].round(5).drop_duplicates().shape[0]
    return {"pts": flat.tolist(), "n_outside": int((~inside).sum()), "n_drawn": int(len(cells)), "n_sites": int(n_sites)}


def year_counts(df):
    """{year: [n_train, n_test]} of a location frame (year rounded)."""
    yr = df["year"].round()
    out = {}
    for (y, t), n in df.groupby([yr, df["is_test"]]).size().items():
        if np.isfinite(y):
            out.setdefault(str(int(y)), [0, 0])[int(t)] = int(n)
    return dict(sorted(out.items()))


def multiclass_targets(t):
    """Class counts per split, most frequent first: {'classes': [[name, n_train, n_test], ...]}."""
    c = pd.crosstab(t.y["label"], t.df["is_test"]).reindex(columns=[False, True], fill_value=0)
    c = c.assign(tot=c.sum(axis=1)).sort_values("tot", ascending=False)
    return {"classes": [[str(k), int(r[False]), int(r[True])] for k, r in c.iterrows()]}


def multilabel_targets(t):
    """Positives per species and split, most prevalent first: {'species': [[name, pos_train, pos_test], ...]}."""
    te = t.df["is_test"].to_numpy()
    y = t.y.to_numpy()
    ptr, pte = y[~te].sum(0), y[te].sum(0)
    order = np.argsort(-(ptr + pte), kind="stable")
    return {"species": [[str(t.y.columns[i]), int(ptr[i]), int(pte[i])] for i in order]}


def regression_targets(t, table):
    """Per target: unit, group, description, n per split, quantiles and a 24-bin histogram per split.

    The histogram range is the 0.5-99.5% quantile range of train + test (values beyond are clipped into the end bins),
    so a few extreme values do not flatten it."""
    spec = registry.get(table)
    meta = pd.read_csv(REPO_ROOT / spec["targets"]).set_index("column") if spec.get("targets") else pd.DataFrame()
    te = t.df["is_test"].to_numpy()
    out = []
    for col in t.y.columns:
        v = t.y[col].to_numpy(float)
        ok = np.isfinite(v)
        lo, hi = np.quantile(v[ok], [0.005, 0.995]) if ok.any() else (0.0, 1.0)
        if hi <= lo:
            hi = lo + 1
        edges = np.linspace(lo, hi, 25)
        hist = [np.histogram(np.clip(v[ok & m], lo, hi), edges)[0].tolist() for m in (~te, te)]
        q = np.quantile(v[ok], [0, .25, .5, .75, 1]) if ok.any() else [np.nan] * 5
        m = meta.loc[col] if col in meta.index else {}
        out.append({"col": col, "unit": clean(m.get("unit")), "group": clean(m.get("group")),
                    "description": clean(m.get("description")), "why": clean(m.get("why")),
                    "n": [int((ok & ~te).sum()), int((ok & te).sum())], "frac_zero": clean(float((v[ok] == 0).mean()) if ok.any() else None),
                    "q": [clean(float(a), 4) for a in q], "edges": [clean(float(a), 4) for a in edges], "hist": hist})
    return {"targets": out}


def readme_info(folder):
    """(relative README path or None, first heading of the README or None) for a dataset folder."""
    rd = folder / "README.md"
    if not rd.exists():
        return None, None
    head = next((ln.lstrip("# ").strip() for ln in rd.read_text().splitlines() if ln.startswith("#")), None)
    return rel(rd), head


def rel(p):
    """Path of `p` relative to the page's folder (datasets/), with forward slashes."""
    return Path(os.path.relpath(p, OUT.parent)).as_posix()


def figures(folder):
    """Relative paths of the dataset's figure PNGs (figures/ or fig/), sorted."""
    out = []
    for sub in ("figures", "fig"):
        out += sorted(rel(p) for p in (folder / sub).glob("*.png"))
    return out


def build(task_names):
    """Page data: {'outline', 'conus', 'datasets': [...]}, one dataset per registry table, tasks in TASKS order."""
    tr = to_albers()
    reg = registry.load_registry()
    by_table = {}
    for name in task_names:
        table = registry.table_of_task(name)
        print(f"[overview] {name} ({table})", flush=True)
        t = load_task(name)  # Task: df (lat, lon, year, emb_year, is_test, als_site_id), y aligned to df
        if t.kind == "multiclass":
            tg = multiclass_targets(t)
        elif t.kind == "multilabel":
            tg = multilabel_targets(t)
        else:
            tg = regression_targets(t, table)
        has_als = "als_site_id" in t.df
        entry = {"name": name, "kind": t.kind, "description": t.description, "n_train": t.n_train, "n_test": t.n_test,
                 "n_lidar": int(t.df["als_site_id"].notna().sum()) if has_als else None,
                 "frac_year_clipped": clean(t.meta.get("frac_year_clipped")), **tg}
        d = by_table.setdefault(table, {"frames": [], "tasks": []})
        d["frames"].append(t.df[["lat", "lon", "year", "is_test"]])
        d["tasks"].append(entry)

    datasets = []
    for table, d in by_table.items():
        spec = reg[table]
        # union of the tasks' rows of this table (tasks may use different subsets, e.g. rows with a label)
        df = pd.concat(d["frames"]).round({"lat": 6, "lon": 6}).drop_duplicates()
        folder = (REPO_ROOT / spec["path"]).parent
        readme, heading = readme_info(folder)
        yrs = df["year"].dropna()
        datasets.append({
            "table": table, "title": TABLE_TITLES.get(table, table), "heading": heading, "readme": readme,
            "path": spec["path"], "radius": clean(registry.table_radius(table)),
            "radius_set": "radius" in spec, "crs": spec.get("source_crs"), "crs_status": spec.get("crs_status"),
            "split": spec.get("split"), "notes": spec.get("notes"), "figures": figures(folder),
            "years": year_counts(df), "year_range": [clean(yrs.min()), clean(yrs.max())] if len(yrs) else None,
            "map": map_points(df, tr), "tasks": d["tasks"],
        })
    return {"outline": us_outline(tr), "conus": [v / 1000 for v in CONUS], "datasets": datasets}


def main(out=None, tasks=None):
    """Build the page data and write the HTML file."""
    global OUT
    if out:
        OUT = Path(out).resolve()
    data = build(tasks or list(TASKS))
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    OUT.write_text(TEMPLATE.replace("__DATA__", blob))
    print(f"[overview] wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB; {len(data['datasets'])} datasets)")


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Benchmark datasets</title>
<style>
:root {
  --bg: #fbfbf9; --panel: #ffffff; --ink: #1d1f22; --muted: #6b7078; --line: #e3e4e0; --soft: #f2f2ee;
  --accent: #1f7a5c; --accent-ink: #0f5a42; --warn: #b4442c; --chip: #eef3f0;
  --train: #3b6fb6; --test: #d0782a; --land: #eceee8; --landline: #c9ccc4;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #141618; --panel: #1b1e21; --ink: #e6e7e8; --muted: #9aa0a6; --line: #2d3135; --soft: #22262a;
    --accent: #45b48c; --accent-ink: #7fd8b6; --warn: #e47b62; --chip: #213029;
    --train: #6f9fe0; --test: #eb9a52; --land: #23272b; --landline: #3a3f45;
  }
}
:root[data-theme="dark"] {
  --bg: #141618; --panel: #1b1e21; --ink: #e6e7e8; --muted: #9aa0a6; --line: #2d3135; --soft: #22262a;
  --accent: #45b48c; --accent-ink: #7fd8b6; --warn: #e47b62; --chip: #213029;
  --train: #6f9fe0; --test: #eb9a52; --land: #23272b; --landline: #3a3f45;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink);
  font: 14px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
main { max-width: 1300px; margin: 0 auto; padding: 20px 16px 60px; }
h1 { font-size: 20px; margin: 0 0 4px; }
h2 { font-size: 17px; margin: 0; }
h3 { font-size: 14px; margin: 0; }
a { color: var(--accent-ink); }
.sub { color: var(--muted); margin: 0 0 14px; max-width: 900px; }
.muted { color: var(--muted); }
.num { font-variant-numeric: tabular-nums; }
.bar { display: flex; flex-wrap: wrap; gap: 10px 18px; align-items: center; margin: 10px 0 14px; }
.theme { margin-left: auto; }
.seg { display: inline-flex; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }
.seg button { border: 0; background: var(--panel); color: var(--ink); padding: 5px 10px; cursor: pointer; font: inherit; font-size: 13px; }
.seg button + button { border-left: 1px solid var(--line); }
.seg button.on { background: var(--accent); color: #fff; }
.wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; background: var(--panel); }
table { border-collapse: collapse; width: 100%; }
th, td { padding: 6px 10px; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; }
th { background: var(--soft); font-weight: 600; font-size: 12px; }
th:first-child, td:first-child, td.l, th.l { text-align: left; }
tr.ds td { background: var(--soft); font-weight: 600; }
tr.ds td a { color: var(--ink); text-decoration: none; }
tr.ds td a:hover { text-decoration: underline; }
tr.tk td:first-child { padding-left: 24px; }
.kind { display: inline-block; font-size: 11px; padding: 1px 7px; border-radius: 999px; background: var(--chip);
  color: var(--accent-ink); text-transform: uppercase; letter-spacing: .03em; }
.card { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; margin: 22px 0; padding: 16px; scroll-margin-top: 10px; }
.card .head { display: flex; flex-wrap: wrap; gap: 4px 14px; align-items: baseline; margin-bottom: 4px; }
.facts { display: flex; flex-wrap: wrap; gap: 6px 22px; margin: 8px 0 12px; font-size: 13px; }
.facts b { font-weight: 600; }
.facts .k { color: var(--muted); font-size: 12px; margin-right: 4px; }
.grid { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: 16px; align-items: start; }
@media (max-width: 860px) { .grid { grid-template-columns: minmax(0, 1fr); } }
.map svg, .chart svg { width: 100%; height: auto; display: block; }
.map .land { fill: var(--land); stroke: var(--landline); stroke-width: 1.2; }
.legend { display: flex; gap: 14px; font-size: 12px; color: var(--muted); align-items: center; flex-wrap: wrap; }
.dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 4px; vertical-align: -1px; }
.dot.tr { background: var(--train); } .dot.te { background: var(--test); }
.chart text { fill: var(--muted); font-size: 11px; }
.chart text.lab { fill: var(--ink); }
.note { font-size: 12px; color: var(--muted); margin: 4px 0; }
.task { border-top: 1px solid var(--line); margin-top: 14px; padding-top: 12px; }
.task .head { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: baseline; }
.ctl { display: flex; flex-wrap: wrap; gap: 8px 14px; align-items: center; margin: 8px 0; font-size: 13px; }
.ctl input[type=search], .ctl select { font: inherit; padding: 4px 6px; border-radius: 6px; border: 1px solid var(--line);
  background: var(--panel); color: var(--ink); }
.inner { border: 1px solid var(--line); border-radius: 8px; overflow: auto; max-height: 420px; background: var(--panel); }
.inner th { position: sticky; top: 0; cursor: pointer; user-select: none; z-index: 1; }
.inner td.bars { width: 45%; min-width: 160px; }
.hb { position: relative; height: 12px; }
.hb span { position: absolute; top: 0; height: 12px; border-radius: 2px; }
.hb .a { background: var(--train); } .hb .b { background: var(--test); }
.regs { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 12px; }
.reg { border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; }
.reg .t { font-weight: 600; font-size: 13px; }
.reg .d { font-size: 12px; color: var(--muted); margin: 2px 0 4px; }
.reg .q { font-size: 12px; color: var(--muted); }
details.figs summary { cursor: pointer; color: var(--accent-ink); font-size: 13px; margin-top: 10px; }
.figgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 10px; margin-top: 8px; }
.figgrid a { display: block; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: #fff; }
.figgrid img { width: 100%; display: block; }
.figgrid .cap { font-size: 11px; color: #555; padding: 3px 6px; }
.stat { display: inline-block; margin-right: 18px; font-size: 13px; }
.stat b { font-size: 15px; }
button.more { font: inherit; font-size: 12px; border: 1px solid var(--line); background: var(--panel); color: var(--ink);
  border-radius: 6px; padding: 3px 10px; cursor: pointer; margin-top: 6px; }
</style>
</head>
<body>
<main>
<div class="bar">
  <div>
    <h1>Benchmark datasets</h1>
    <p class="sub">Every evaluation table of the baseline benchmark and the tasks built from it, as the probes see them
    (computed with <code>eagle_bench.tasks.load_task</code>). Train/test is the split stored with each dataset. Maps show
    one dot per split and 4&nbsp;km cell (CONUS only). Built by <code>scripts/baseline_eval/15_datasets_html.py</code>.</p>
  </div>
  <div class="seg theme" id="theme"><button data-t="auto" class="on">Auto</button><button data-t="light">Light</button><button data-t="dark">Dark</button></div>
</div>
<div class="wrap"><table id="overview"></table></div>
<div id="cards"></div>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById("data").textContent);
const fmt = n => n == null ? "–" : Number(n).toLocaleString("en-US");
const pct = x => x == null ? "–" : (100 * x).toFixed(x < 0.01 && x > 0 ? 1 : 0) + "%";
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const sig = x => x == null ? "–" : Math.abs(x) >= 100 ? x.toFixed(0) : Math.abs(x) >= 10 ? x.toFixed(1) : Math.abs(x) >= 1 ? x.toFixed(2) : x.toPrecision(2);
const KIND = {multiclass: "classes", multilabel: "species", regression: "targets"};

// theme
(function () {
  const root = document.documentElement, seg = document.getElementById("theme");
  let t = "auto"; try { t = localStorage.getItem("ds-theme") || "auto"; } catch (e) {}
  const set = v => { t = v; if (v === "auto") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", v);
    seg.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.t === v));
    try { localStorage.setItem("ds-theme", v); } catch (e) {} };
  seg.addEventListener("click", e => e.target.dataset.t && set(e.target.dataset.t)); set(t);
})();

function nTargets(t) { return (t.classes || t.species || t.targets || []).length; }

// overview table
(function () {
  let h = `<thead><tr><th class="l">dataset / task</th><th class="l">kind</th><th>train</th><th>test</th><th>test share</th>
    <th>lidar matched</th><th>targets</th><th>radius (m)</th><th>years</th></tr></thead><tbody>`;
  for (const d of D.datasets) {
    const yr = d.year_range ? (d.year_range[0] === d.year_range[1] ? d.year_range[0] : d.year_range.join("–")) : "–";
    h += `<tr class="ds"><td colspan="7"><a href="#${d.table}">${esc(d.title)}</a> <span class="muted" style="font-weight:400">${esc(d.table)}</span></td>
      <td class="num">${d.radius}${d.radius_set ? "" : "*"}</td><td class="num">${yr}</td></tr>`;
    for (const t of d.tasks) {
      const n = t.n_train + t.n_test;
      h += `<tr class="tk"><td><a href="#${d.table}--${t.name}">${esc(t.name)}</a></td><td class="l"><span class="kind">${t.kind}</span></td>
        <td class="num">${fmt(t.n_train)}</td><td class="num">${fmt(t.n_test)}</td><td class="num">${pct(t.n_test / n)}</td>
        <td class="num">${t.n_lidar == null ? "–" : pct(t.n_lidar / n)}</td><td class="num">${fmt(nTargets(t))} ${KIND[t.kind]}</td><td></td><td></td></tr>`;
    }
  }
  h += `</tbody>`;
  document.getElementById("overview").innerHTML = h;
})();

function mapSVG(d) {
  const [x0, y0, x1, y1] = D.conus, w = x1 - x0, hgt = y1 - y0;
  const p = d.map.pts, r = d.map.n_drawn > 3000 ? 5 : d.map.n_drawn > 800 ? 7 : 10;
  let tr = "", te = "";
  for (let i = 0; i < p.length; i += 3) {
    const c = `<circle cx="${p[i]}" cy="${p[i + 1]}" r="${r}"/>`;
    if (p[i + 2]) te += c; else tr += c;
  }
  return `<svg viewBox="${x0} ${-y1} ${w} ${hgt}" role="img" aria-label="map of ${esc(d.title)} sites">
    <path class="land" d="${D.outline}"/>
    <g fill="var(--train)" fill-opacity="0.75">${tr}</g><g fill="var(--test)" fill-opacity="0.85">${te}</g></svg>`;
}

function yearsSVG(years) {
  const ks = Object.keys(years); if (!ks.length) return "";
  const lo = +ks[0], hi = +ks[ks.length - 1], n = hi - lo + 1;
  const W = 420, H = 120, padL = 34, padB = 18, bw = (W - padL) / n;
  const max = Math.max(...ks.map(k => years[k][0] + years[k][1]));
  let s = "";
  for (let y = lo; y <= hi; y++) {
    const v = years[y] || [0, 0], x = padL + (y - lo) * bw;
    const h0 = (H - padB) * v[0] / max, h1 = (H - padB) * v[1] / max;
    s += `<rect x="${x + 0.5}" y="${H - padB - h0}" width="${Math.max(bw - 1, 1)}" height="${h0}" fill="var(--train)"><title>${y}: ${fmt(v[0])} train, ${fmt(v[1])} test</title></rect>`;
    s += `<rect x="${x + 0.5}" y="${H - padB - h0 - h1}" width="${Math.max(bw - 1, 1)}" height="${h1}" fill="var(--test)"><title>${y}: ${fmt(v[0])} train, ${fmt(v[1])} test</title></rect>`;
  }
  const step = Math.max(1, Math.ceil(n / 8));
  for (let y = lo; y <= hi; y += step) s += `<text x="${padL + (y - lo + 0.5) * bw}" y="${H - 4}" text-anchor="middle">${y}</text>`;
  s += `<text x="${padL - 4}" y="10" text-anchor="end">${fmt(max)}</text><text x="${padL - 4}" y="${H - padB}" text-anchor="end">0</text>`;
  return `<svg viewBox="0 0 ${W} ${H}">${s}</svg>`;
}

function histSVG(t) {
  const W = 280, H = 70, padB = 14, n = t.hist[0].length, bw = W / n;
  const tot = [t.hist[0].reduce((a, b) => a + b, 0) || 1, t.hist[1].reduce((a, b) => a + b, 0) || 1];
  const dens = t.hist.map((h, j) => h.map(v => v / tot[j]));
  const max = Math.max(...dens[0], ...dens[1]) || 1;
  let s = "";
  for (let j = 0; j < 2; j++) {
    let path = `M0,${H - padB}`;
    dens[j].forEach((v, i) => { const y = H - padB - (H - padB - 2) * v / max; path += ` L${i * bw},${y} L${(i + 1) * bw},${y}`; });
    path += ` L${W},${H - padB}`;
    s += `<path d="${path}" fill="${j ? "var(--test)" : "var(--train)"}" fill-opacity="${j ? 0.25 : 0.3}" stroke="${j ? "var(--test)" : "var(--train)"}" stroke-width="1.3"/>`;
  }
  s += `<text x="0" y="${H - 2}">${sig(t.edges[0])}</text><text x="${W}" y="${H - 2}" text-anchor="end">${sig(t.edges[t.edges.length - 1])}</text>`;
  return `<svg viewBox="0 0 ${W} ${H}">${s}</svg>`;
}

// sortable / filterable count table (classes or species)
function countTable(host, rows, t, isSpecies) {
  const nt = [t.n_train, t.n_test];
  const st = {key: 3, dir: -1, q: "", limit: 25};
  const cols = isSpecies ? ["species", "train +", "test +", "total", "prev. train", "prev. test"] : ["class", "train", "test", "total", "share train", "share test"];
  const data = rows.map(r => [r[0], r[1], r[2], r[1] + r[2], r[1] / nt[0], r[2] / nt[1]]);
  const both = k => data.filter(r => r[1] >= k && r[2] >= k).length;
  host.innerHTML = `<div class="ctl"><span class="stat"><b>${fmt(data.length)}</b> ${isSpecies ? "species" : "classes"}</span>
    <span class="stat"><b>${fmt(both(1))}</b> with ≥1 in both splits</span><span class="stat"><b>${fmt(both(5))}</b> ≥5</span>
    <span class="stat"><b>${fmt(both(20))}</b> ≥20</span>
    <input type="search" placeholder="filter ${isSpecies ? "species" : "classes"}…"></div><div class="inner"></div>`;
  const box = host.querySelector(".inner");
  host.querySelector("input").addEventListener("input", e => { st.q = e.target.value.toLowerCase(); draw(); });
  function draw() {
    let r = data.filter(x => !st.q || x[0].toLowerCase().includes(st.q));
    r.sort((a, b) => st.key === 0 ? st.dir * a[0].localeCompare(b[0]) : st.dir * (a[st.key] - b[st.key]));
    const shown = r.slice(0, st.limit), mx = Math.max(...data.map(x => Math.max(x[4], x[5]))) || 1;
    let h = `<table><thead><tr>${cols.map((c, i) => `<th class="${i ? "" : "l"}" data-k="${i}">${c}${st.key === i ? (st.dir > 0 ? " ▲" : " ▼") : ""}</th>`).join("")}<th class="l">${isSpecies ? "prevalence" : "share"} (train / test)</th></tr></thead><tbody>`;
    for (const x of shown) {
      h += `<tr><td>${esc(x[0])}</td><td class="num">${fmt(x[1])}</td><td class="num">${fmt(x[2])}</td><td class="num">${fmt(x[3])}</td>
        <td class="num">${pct(x[4])}</td><td class="num">${pct(x[5])}</td>
        <td class="bars"><div class="hb"><span class="a" style="left:0;width:${50 * x[4] / mx}%"></span><span class="b" style="left:50%;width:${50 * x[5] / mx}%"></span></div></td></tr>`;
    }
    h += `</tbody></table>`;
    box.innerHTML = h;
    box.querySelectorAll("th[data-k]").forEach(th => th.addEventListener("click", () => {
      const k = +th.dataset.k; st.dir = st.key === k ? -st.dir : (k ? -1 : 1); st.key = k; draw(); }));
    const old = host.querySelector("button.more"); if (old) old.remove();
    if (r.length > st.limit) {
      const b = document.createElement("button"); b.className = "more"; b.textContent = `show all ${fmt(r.length)}`;
      b.onclick = () => { st.limit = Infinity; draw(); }; host.appendChild(b);
    }
  }
  draw();
}

function regBlock(host, t) {
  let h = `<div class="regs">`;
  let g = null;
  for (const r of t.targets) {
    h += `<div class="reg"><div class="t">${esc(r.col)} <span class="muted" style="font-weight:400">${esc(r.unit || "")}${r.group ? " · " + esc(r.group) : ""}</span></div>
      <div class="d">${esc(r.description || "")}</div>${histSVG(r)}
      <div class="q num">n ${fmt(r.n[0])} / ${fmt(r.n[1])} · median ${sig(r.q[2])} (IQR ${sig(r.q[1])}–${sig(r.q[3])}) · range ${sig(r.q[0])}–${sig(r.q[4])}${r.frac_zero ? " · zeros " + pct(r.frac_zero) : ""}</div></div>`;
  }
  host.innerHTML = h + `</div><div class="note">Histograms are densities per split over the 0.5–99.5% range (outer values in the end bins).</div>`;
}

// cards
(function () {
  const host = document.getElementById("cards");
  for (const d of D.datasets) {
    const el = document.createElement("section");
    el.className = "card"; el.id = d.table;
    const split = d.split ? `${esc(d.split.col)} = ${esc(JSON.stringify(d.split.test))} → test` : "–";
    const outside = d.map.n_outside ? ` · ${fmt(d.map.n_outside)} rows outside CONUS not drawn` : "";
    el.innerHTML = `<div class="head"><h2>${esc(d.title)}</h2><span class="muted">${esc(d.table)}</span>
        ${d.readme ? `<a href="${esc(d.readme)}">README</a>` : ""}</div>
      ${d.heading ? `<div class="muted">${esc(d.heading)}</div>` : ""}
      <div class="facts">
        <span><span class="k">sites</span><b class="num">${fmt(d.map.n_sites)}</b></span>
        <span><span class="k">radius</span><b>${d.radius} m</b>${d.radius_set ? "" : " <span class='muted'>(default, not set in registry)</span>"}</span>
        <span><span class="k">years</span><b>${d.year_range ? d.year_range.join("–") : "–"}</b></span>
        <span><span class="k">split</span>${split}</span>
        <span><span class="k">CRS</span>${esc(d.crs_status || "")}</span>
        <span><span class="k">table</span><code>${esc(d.path)}</code></span>
      </div>
      <div class="grid">
        <div class="map">${mapSVG(d)}<div class="legend"><span><span class="dot tr"></span>train</span><span><span class="dot te"></span>test</span>
          <span>${fmt(d.map.n_drawn)} dots${outside}</span></div></div>
        <div><h3>Survey year</h3><div class="chart">${yearsSVG(d.years)}</div>
          <div class="note">Rows per year (train below, test stacked), union of the tasks' rows.</div>
          ${d.notes ? `<div class="note"><b>Notes:</b> ${esc(d.notes)}</div>` : ""}
          ${d.crs ? `<div class="note"><b>Source CRS:</b> ${esc(d.crs)} (${esc(d.crs_status || "")})</div>` : ""}</div>
      </div>`;
    for (const t of d.tasks) {
      const tk = document.createElement("div");
      tk.className = "task"; tk.id = `${d.table}--${t.name}`;
      const n = t.n_train + t.n_test;
      tk.innerHTML = `<div class="head"><h3>${esc(t.name)}</h3><span class="kind">${t.kind}</span>
        <span class="muted">${esc(t.description)}</span></div>
        <div class="facts"><span><span class="k">train</span><b class="num">${fmt(t.n_train)}</b></span>
        <span><span class="k">test</span><b class="num">${fmt(t.n_test)}</b> (${pct(t.n_test / n)})</span>
        <span><span class="k">lidar matched</span><b>${t.n_lidar == null ? "–" : pct(t.n_lidar / n)}</b></span>
        <span><span class="k">imagery year clipped to 2017–2025</span>${pct(t.frac_year_clipped)}</span></div><div class="body"></div>`;
      const body = tk.querySelector(".body");
      if (t.kind === "multiclass") countTable(body, t.classes, t, false);
      else if (t.kind === "multilabel") countTable(body, t.species, t, true);
      else regBlock(body, t);
      el.appendChild(tk);
    }
    if (d.figures.length) {
      const f = document.createElement("details"); f.className = "figs";
      f.innerHTML = `<summary>Dataset figures (${d.figures.length}, from the dataset folder)</summary><div class="figgrid">${
        d.figures.map(p => `<a href="${esc(p)}" target="_blank"><img loading="lazy" src="${esc(p)}" alt="${esc(p)}"><div class="cap">${esc(p.split("/").pop())}</div></a>`).join("")}</div>`;
      el.appendChild(f);
    }
    host.appendChild(el);
  }
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", help=f"output HTML (default {OUT.relative_to(REPO_ROOT)})")
    ap.add_argument("--tasks", nargs="*", help="subset of tasks (default: all registered tasks)")
    a = ap.parse_args()
    main(a.out, a.tasks)
