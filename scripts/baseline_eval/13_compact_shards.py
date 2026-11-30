"""Merge the many small part_*.parquet shards of a feature dir into one file per dir (fast loading from /work).

    pixi run --manifest-path envs/eagle-bench/pixi.toml python scripts/baseline_eval/13_compact_shards.py \
        $WORK/benchmarking/features/lidr_stdmetrics/r{15,22.9,30,50,100} --trash $WORK/benchmarking/trash

For each dir: read every part_*.parquet (0-column files, batches of empty discs written before 2026-11-25, are
skipped), concatenate, check that als_site_id is unique (else stop: duplicates mean a bad earlier run), write
<dir>.compact/part_00000.parquet, read it back and compare with the concatenation, then move <dir> to
<trash>/<name>_shards_<date> and <dir>.compact to <dir>. Resuming 05_lidr_metrics.py afterwards continues at
part_00001. Run it only when no job is writing to or reading from the dirs.
"""

import argparse
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd


def compact(d, trash, key, workers):
    """Merge the shards of `d` into d/part_00000.parquet (via d.compact and a swap); old dir moved to `trash`."""
    d = Path(d)
    files = sorted(d.glob("part_*.parquet"))
    others = [f for f in d.iterdir() if f not in set(files)]
    if others:
        raise SystemExit(f"{d}: unexpected files {others[:5]}")
    if len(files) <= 1:
        print(f"[compact] {d}: {len(files)} file, nothing to do", flush=True)
        return
    t0 = time.time()
    with ThreadPoolExecutor(workers) as ex:  # /work is latency-bound: read in parallel
        tables = [t for t in ex.map(pd.read_parquet, files) if t.shape[1]]
    df = pd.concat(tables, ignore_index=True)
    dup = df[key].duplicated().sum()
    if dup:
        raise SystemExit(f"{d}: {dup} duplicated {key}")
    tmp = d.with_name(d.name + ".compact")
    tmp.mkdir()
    df.to_parquet(tmp / "part_00000.parquet", index=False)
    back = pd.read_parquet(tmp / "part_00000.parquet")
    pd.testing.assert_frame_equal(back, df)
    dest = Path(trash) / f"{d.parent.name}_{d.name}_shards_{time.strftime('%Y%m%d')}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(d), str(dest))
    tmp.rename(d)
    print(f"[compact] {d}: {len(files)} files ({len(files) - len(tables)} empty) -> 1 file, {len(df)} rows, "
          f"{df.shape[1]} columns, {time.time() - t0:.0f} s; old shards in {dest}", flush=True)


def main():
    """Compact each dir given on the command line."""
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--trash", required=True, help="where the old shard dirs go (delete them once checked)")
    ap.add_argument("--key", default="als_site_id", help="column that must be unique")
    ap.add_argument("--workers", type=int, default=32, help="parallel reads")
    a = ap.parse_args()
    for d in a.dirs:
        compact(d, a.trash, a.key, a.workers)


if __name__ == "__main__":
    main()
