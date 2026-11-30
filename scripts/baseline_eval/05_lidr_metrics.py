"""Standard lidar metrics (lidR::stdmetrics + terrain) for every cached benchmark cookie (CPU; resumable).

On Delta, run it through the sbatch wrapper (defaults are the settings of the full run, 2026-11-25):

    sbatch scripts/baseline_eval/lidr_metrics_delta.sbatch          # task radii -> r15, r30, r50, r100 (default)

Done when the job log $WORK/benchmarking/logs/lidr-metrics-<job>.out ends with "[lidr_delta] <date> done" and has no
"[lidr] batch ... failed" lines (failed batches are retried by a resubmit). Rerunning when everything is done only
prints "[lidr] r=<R> m: N done, 0 cached cookies to process" per radius. Directly:

    pixi run --manifest-path envs/eagle-bench/pixi.toml env PYTHONPATH=src python scripts/baseline_eval/05_lidr_metrics.py \
        --cache $WORK/benchmarking/als_cache --out $WORK/benchmarking/features/lidr_stdmetrics --workers 28
    ... --radii 22.9                    # only the sites of tables with this (capped) radius
    ... --limit 50                      # trial

--radius-m defaults to "task": each site is computed at the registry radius of every table that uses it (capped at 100
m, eagle_bench.tasks.lidar_site_radii) and written to r<radius>/. A number (--radius-m 50) computes that disc for
EVERY site into the same r<radius>/ dir, mixing in sites whose tasks use another radius: only for experiments, and
then with a separate --out (an argument-less run did this by accident, 2026-11-28).

For each batch of cookies: crop to the disc, drop noise points (classes 7, 18), clamp heights below ground to 0, write the points to a local temporary parquet, run
scripts/baseline_eval/lidr_metrics.R in the lidR pixi env (envs/lidr), and save
<out>/r<radius>/part_*.parquet (one row per als_site_id, ~--part-rows rows per part; see the R script for the columns).
Dirs written before 2026-11-30 (one file per batch, 25k files in r100) were merged with 13_compact_shards.py.
Memory: 100 m cookies have up to ~1M points; 92 workers x batch 10 was OOM-killed in 180 GB, 64 x 2 worked.
Probe with and without the terrain columns ({radius} = each task's lidar radius). Intensity metrics (i*), n and area are
stored but excluded from the probe (uncalibrated across collections / pulse density; decision 2026-11-29):

    python scripts/baseline_eval/02_linear_probe.py --embeddings '$WORK/benchmarking/features/lidr_stdmetrics/r{radius}' --exclude "^i|^n$|^area$" --model lidr_std_terrain
    python scripts/baseline_eval/02_linear_probe.py --embeddings '$WORK/benchmarking/features/lidr_stdmetrics/r{radius}' --exclude "^i|^n$|^area$|^terrain_|^n_ground$" --model lidr_std
"""

import argparse
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from eagle_als.cache import cookie_path, read_manifest  # noqa: E402
from eagle_als.fetch import load_cookie  # noqa: E402
from eagle_bench.tasks import lidar_site_radii  # noqa: E402

BENCH = Path("/home/jovyan/data-store/data/iplant/home/shared/esiil/als/benchmarking")
PIXI = Path.home() / ".pixi/bin/pixi"
NOISE_CLASSES = (7, 18)  # ASPRS low / high noise


def cookie_points(sid, cache, radius):
    """Points of cookie `sid` within `radius` m of the site, noise removed, as the columns lidr_metrics.R reads.

    Z = height above ground (clamped at 0), Zabs = elevation; X, Y are offsets from the site centre (m).
    """
    # load_cookie -> (arrays: xyz relative to the site, hag, intensity, return numbers, classification; metadata)
    c, meta = load_cookie(cookie_path(cache, sid))
    xyz = c["xyz"]
    # noise classes 7 / 18 are still in the cache (the PDAL range filter in eagle_als.fetch ORs its ranges)
    keep = (xyz[:, 0] ** 2 + xyz[:, 1] ** 2 <= radius**2) & ~np.isin(c["classification"], NOISE_CLASSES)
    return pd.DataFrame({
        "site": sid, "X": xyz[keep, 0].astype(np.float64), "Y": xyz[keep, 1].astype(np.float64),
        # heights below ground clamped to 0, as in lidR practice (normalized Z < 0 breaks e.g. zentropy)
        "Z": np.clip(c["hag"][keep], 0, None).astype(np.float64), "Zabs": xyz[keep, 2].astype(np.float64),
        "Intensity": c["intensity"][keep].astype(np.int32), "ReturnNumber": c["return_number"][keep].astype(np.int32),
        "NumberOfReturns": c["number_of_returns"][keep].astype(np.int32),
        "Classification": c["classification"][keep].astype(np.int32)})


def main():
    """Work out the (site, radius) pairs still to compute and run the metrics for each radius."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=str(BENCH / "als_cache"))
    ap.add_argument("--out", default=str(BENCH / "features/lidr_stdmetrics"))
    ap.add_argument("--radius-m", default="task", help="'task' (registry radius per task, capped; default) or a disc radius "
                    "in m for every site (experiments only: use a separate --out)")
    ap.add_argument("--radii", default=None, help="with --radius-m task: only these radii (comma list)")
    ap.add_argument("--batch", type=int, default=100)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--workers", type=int, default=1, help="batches processed in parallel")
    ap.add_argument("--part-rows", type=int, default=5000, help="rows per output part (batch results are buffered and "
                    "written together: many small files made loading from /work slow, 2026-11-30)")
    a = ap.parse_args()

    sites = pd.read_parquet(Path(a.cache) / "sites.parquet")["als_site_id"]
    if a.radius_m == "task":
        pairs = lidar_site_radii()  # DataFrame (als_site_id, radius_m): every cookie/radius pair the tasks need
        if a.radii:
            pairs = pairs[pairs.radius_m.isin([float(r) for r in a.radii.split(",")])]
    else:
        pairs = pd.DataFrame({"als_site_id": sites, "radius_m": float(a.radius_m)})
    # cached = status "ok" in the cache manifest (stat-ing 86k files on the iRODS mount takes many minutes)
    # read_manifest -> one row per fetched site (site_id, status ok / empty / error, ...)
    cached = set(read_manifest(a.cache).query("status == 'ok'")["site_id"].astype(str))
    for radius, grp in pairs.groupby("radius_m"):
        out = Path(a.out) / f"r{radius:g}"
        out.mkdir(parents=True, exist_ok=True)
        done = set()
        for f in out.glob("part_*.parquet"):
            t = pd.read_parquet(f)  # 0-column files: batches of empty discs written before 2026-11-25
            if "als_site_id" in t:
                done |= set(t["als_site_id"])
        todo = [s for s in grp["als_site_id"] if s not in done and s in cached]
        if a.limit:
            todo = todo[: a.limit]
        print(f"[lidr] r={radius:g} m: {len(done)} done, {len(todo)} cached cookies to process -> {out}", flush=True)
        if todo:
            process(a, radius, todo, out)


def process(a, radius, todo, out):
    """Compute the metrics of the cookies `todo` at `radius` in batches of --batch cookies (one Rscript call per
    batch, --workers batches at a time) and write the rows to `out` in parts of about --part-rows rows (an interrupted
    run loses at most the unwritten buffer; those cookies are recomputed by the next run)."""
    # next shard = highest existing index + 1 (not the file count: an interrupted run leaves gaps, and counting
    # then overwrote existing shards, 2026-11-25)
    first_shard = 1 + max((int(f.stem.split("_")[1]) for f in out.glob("part_*.parquet")), default=-1)
    t0 = time.time()
    batches = [todo[s : s + a.batch] for s in range(0, len(todo), a.batch)]
    env = dict(os.environ, OMP_NUM_THREADS="1")  # one core per Rscript; parallelism comes from --workers

    def run(k, ids, tmp):
        """Batch k: write the cropped points to tmp, run lidr_metrics.R. Returns (number of cookies handled, 0 if
        Rscript failed so they are retried by the next run; metrics DataFrame or None)."""
        frames = []
        for sid in ids:
            try:
                frames.append(cookie_points(sid, a.cache, radius))
            except Exception as e:  # unreadable cookie: skipped, reported
                print(f"[lidr] {sid}: {type(e).__name__}: {e}", flush=True)
        frames = [f for f in frames if len(f)]  # empty disc (edge sites): no row, no file
        if not frames:
            return len(ids), None
        src, dst = Path(tmp) / f"points_{k}.parquet", Path(tmp) / f"metrics_{k}.parquet"
        pd.concat(frames, ignore_index=True).to_parquet(src, index=False)
        r = subprocess.run([str(PIXI), "run", "--manifest-path", str(ROOT / "envs/lidr/pixi.toml"), "Rscript",
                            str(ROOT / "scripts/baseline_eval/lidr_metrics.R"), str(src), str(dst)], env=env)
        if r.returncode != 0:  # failed batch: reported and skipped (retried by the next run), the others go on
            print(f"[lidr] batch {k} failed (Rscript exit {r.returncode}): {', '.join(ids)}", flush=True)
            src.unlink(missing_ok=True)
            return 0, None
        res = pd.read_parquet(dst)
        src.unlink()
        dst.unlink()
        return len(ids), res

    buf, part = [], first_shard

    def flush():
        """Write the buffered batch results as one part."""
        nonlocal buf, part
        if buf:
            pd.concat(buf, ignore_index=True).to_parquet(out / f"part_{part:05d}.parquet", index=False)
            buf, part = [], part + 1

    n = 0
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(a.workers) as ex:
        for f in as_completed([ex.submit(run, k, ids, tmp) for k, ids in enumerate(batches)]):
            done_k, res = f.result()
            n += done_k
            if res is not None:
                buf.append(res)
                if sum(map(len, buf)) >= a.part_rows:
                    flush()
            rate = n / (time.time() - t0)
            print(f"[lidr] {n}/{len(todo)}, {rate:.2f} cookies/s, ETA {(len(todo) - n) / max(rate, 1e-9) / 3600:.1f} h", flush=True)
        flush()


if __name__ == "__main__":
    main()
