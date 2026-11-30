#!/bin/bash
# Fetch the 3DEP cookies of every benchmark site not yet cached (run_lidar_cache.sh -> eagle_als.cache) on an NCSA
# Delta CPU node. Resumable: --max-hours stops cleanly before the time limit; just resubmit. Extra args go to
# eagle_als.cache. Rebuild the site table first when a registry table changes:
#   pixi run ... python scripts/baseline_eval/03_lidar_sites.py --out $W/als_cache/sites.parquet
#   sbatch scripts/baseline_eval/lidar_cache_delta.sbatch
# Rate: ~10 cookies/s with 64 workers on 32 CPUs (2026-11-12 run). Log: $W/logs/lidar-cache-<job>.out, details in
# $W/als_cache/logs/cache_*.log. Progress / result: eagle_als.cache.read_manifest($W/als_cache).status.value_counts().
#SBATCH --job-name=lidar-cache
#SBATCH --account=bjud-delta-cpu
#SBATCH --partition=cpu
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=/work/hdd/bjud/sammlapp/benchmarking/logs/%x-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
echo "[cache_delta] $(date) $(hostname) job $SLURM_JOB_ID: $*"
BENCH=/work/hdd/bjud/sammlapp/benchmarking WORKERS=${WORKERS:-64} \
    bash scripts/baseline_eval/run_lidar_cache.sh --max-hours 3.7 "$@"
echo "[cache_delta] $(date) done"
