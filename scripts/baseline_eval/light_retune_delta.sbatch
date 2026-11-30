#!/bin/bash
# Tune the light-probe l2 of small tasks (14_tune_light_l2.py -> light_l2.yaml), then rerun every light probe
# (features only, +location, location alone) so results/light/ uses it. Arguments go to 14_tune_light_l2.py.
#   sbatch scripts/baseline_eval/light_retune_delta.sbatch --tasks ofo_trees
# Budget: 16 cores x 4 h = 64 CPU-hours at most (AGENTS.md threshold: 300).
#SBATCH --job-name=eagle-light-retune
#SBATCH --account=bjud-delta-cpu
#SBATCH --partition=cpu
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=04:00:00
#SBATCH --output=/work/hdd/bjud/sammlapp/benchmarking/logs/%x-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
run() { ~/.pixi/bin/pixi run --manifest-path envs/eagle-bench/pixi.toml env PYTHONPATH=src "$@"; }
echo "[retune] $(date) $(hostname) job $SLURM_JOB_ID: $*"
run python scripts/baseline_eval/14_tune_light_l2.py "$@"
cat scripts/baseline_eval/light_l2.yaml
run python scripts/baseline_eval/06_location_baseline.py --light --n-jobs "$SLURM_CPUS_PER_TASK"
for m in alphaearth_center naip_clay forpt lidr_std_terrain lidr_std; do
  echo "[retune] $(date) $m"
  run python scripts/baseline_eval/02_linear_probe.py --features $m --light --n-jobs "$SLURM_CPUS_PER_TASK"
  run python scripts/baseline_eval/02_linear_probe.py --features $m --light --with-location --n-jobs "$SLURM_CPUS_PER_TASK"
done
echo "[retune] $(date) done"
