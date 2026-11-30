#!/bin/bash
# lidR stdmetrics (+ terrain) of every cached eval cookie (05_lidr_metrics.py) on an NCSA Delta CPU node, one
# single-threaded Rscript per worker. Resumable: a time-out or failed batches just need a resubmit.
#   sbatch scripts/baseline_eval/lidr_metrics_delta.sbatch                 # all task radii (the normal run)
#   sbatch scripts/baseline_eval/lidr_metrics_delta.sbatch --radii 22.9    # only sites of tables with this radius
# Extra arguments go to 05_lidr_metrics.py and override the defaults below (last one wins). Do not pass --radius-m <number>
# here: it computes that disc for every site into the task dirs (see the script's docstring).
# Output: $WORK/benchmarking/features/lidr_stdmetrics/r<R>/part_*.parquet (the features dir, eagle_bench.feature_sets). Log: $WORK/benchmarking/logs/lidr-metrics-<job>.out.
# Finished = log ends with "[lidr_delta] <date> done" (sacct State COMPLETED) and has no "[lidr] batch ... failed" lines;
# per radius it prints "[lidr] r=<R> m: N done, M cached cookies to process" and progress "[lidr] n/M ...".
# Cost: ~1.2 core-s per 50 m cookie, ~7 core-s per 100 m cookie: the full run (82k cookies) took 1 h 20 min for r100.
# 96 cores x 3 h = 288 CPU-h at most (AGENTS.md: ask before > 300 CPU-h). Memory: 100 m cookies have up to ~1M points;
# 92 workers x batch 10 was OOM-killed in 180 GB (job 24522657), 64 x 2 worked (24526193), hence the defaults.
#SBATCH --job-name=lidr-metrics
#SBATCH --account=bjud-delta-cpu
#SBATCH --partition=cpu
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=96
#SBATCH --mem=180G
#SBATCH --time=03:00:00
#SBATCH --output=/work/hdd/bjud/sammlapp/benchmarking/logs/%x-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
W=/work/hdd/bjud/sammlapp/benchmarking
echo "[lidr_delta] $(date) $(hostname) job $SLURM_JOB_ID: $*"
ulimit -c 0
~/.pixi/bin/pixi run --manifest-path envs/eagle-bench/pixi.toml env PYTHONPATH=src \
    python scripts/baseline_eval/05_lidr_metrics.py --cache "$W/als_cache" --out "$W/features/lidr_stdmetrics" \
    --radius-m task --workers 64 --batch 2 "$@"
echo "[lidr_delta] $(date) done"
