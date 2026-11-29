# Baseline evaluation: AlphaEarth embeddings + linear probes

Scores frozen embeddings with a linear probe on the whole benchmark suite, as a reference for the lidar
encoder. First baseline: **AlphaEarth Foundations (AEF) annual embeddings** (64-d, 10 m, 2017-2025). Reusable
code is in `src/eagle_bench/` (see its README); scripts here only wire it together.

**Status: extracted for all 15 tasks, centre pixel, through Google Earth Engine (2026-11-10); probe rerun with the torch probe 2026-11-12** (results in
`results/alphaearth_center/`). The COG route below was only run for NLCD (`results/alphaearth/`, disc and centre).

## Scripts: how to run them and how to tell they finished (NCSA Delta)

`$W = /work/hdd/bjud/sammlapp/benchmarking`. Every script is resumable (rerun the same command; finished items are
skipped). The sbatch wrappers carry the settings of the last full run, so **run them without extra arguments for the
normal job**; extra arguments go to the Python script and override the defaults. Each wrapper's log is
`$W/logs/<job-name>-<jobid>.out` and ends with `[<name>_delta] <date> done` when the script returned without error
(check `sacct -j <jobid>` too). The header of each file has the details.

| step | command (normal run) | output | finished when |
|---|---|---|---|
| site table | `python 03_lidar_sites.py --out $W/als_cache/sites.parquet` | `sites.parquet` | prints site counts |
| cookie cache | `BENCH=$W WORKERS=64 bash run_lidar_cache.sh --max-hours 7` (tmux) | `$W/als_cache/cookies` | manifest has no pending sites (`read_manifest(...).status.value_counts()`) |
| cookie QC | `10_cookie_qc.py --cache $W/als_cache --workers 28` | `qc_r50.parquet` | prints flagged counts |
| ForPT | `sbatch -p gpuA100x4 -t 16:00:00 embed_forpt_delta.sbatch` (task radii by default) | `$W/embeddings/forpt/r<R>_z` | log `forpt-embed-<job>.out` ends with `done` |
| lidR stdmetrics | `sbatch lidr_metrics_delta.sbatch` (task radii, 64 workers x batch 2) | `$W/features/lidr_stdmetrics/r<R>` | log `lidr-metrics-<job>.out` ends with `done`, no `batch ... failed` lines |
| Clay NAIP | `09_fetch_naip_clay.py --out $W/naip_clay --workers 16` | `$W/naip_clay/pooled/<task>.parquet` | prints per-task coverage |
| probe | `sbatch probe_delta.sbatch --embeddings '<dir>/r{radius}' --model <name>` (all tasks) | `results/<model>/summary.*` | log `eagle-probe-<job>.out` ends with `done`; `summary.md` lists all tasks |

Radii: area-based features use each table's `radius` in `datasets/registry.yaml`, capped at 100 m (`--radius-m task`,
now the default of 04 and 05). A numeric `--radius-m` computes that disc for every site into the same `r<R>` dirs: only
for experiments, with a separate `--out`. After a registry radius changes, run only the new radius: `--radii <R>`.

### Earth Engine route (recommended)

The COGs are band-interleaved: each of the 64 bands is a separate ~0.5 MB zstd block of 1024 x 1024 px, so one
pixel's vector costs ~32 MB and the whole suite ~1.07 TB (33,464 blocks, ~5 h at the 2 blocks/s measured on
CyVerse). Earth Engine returns only the sampled pixels: all 95,410 points in ~7 min.

    earthengine authenticate --auth_mode=notebook        # once per machine
    python scripts/baseline_eval/01_extract_aef_ee.py --project eagle-lidar
    python scripts/baseline_eval/02_linear_probe.py --points datasets/raw/aef/points_ee --pooling center \
        --model alphaearth_center --n-jobs 4

Validated against the COG extraction: cosine similarity median 1.000 over the 892 NLCD points (5th percentile
0.988), same image year for every point, which also settles the orientation check below. No point was masked
and none needed a year other than its (clipped) survey year.

### Clay v1.5 NAIP embeddings (`09_fetch_naip_clay.py`)

Pre-computed 1024-d embeddings of 256 x 256 px NAIP chips (256 m at 1 m, ~154 m at 60 cm), averaged over a disc around each point with a radius per task (`radius` in `datasets/registry.yaml`). Run procedure for another machine: CLAUDE.md, section "Runbook: Clay NAIP embeddings". Files are read whole and dropped; only the pooled
embedding per point is kept (`pooled/<task>.parquet`). Details in `src/eagle_bench/naip_clay.py` and the working doc.

## Tasks (16 entries, 10 datasets)

| task | kind | rows (train/test) | label | notes |
|---|---|---|---|---|
| `nlcd` | multiclass | 892 | NLCD Level II class | class-balanced subset |
| `lfrdb_ecosys`, `lfrdb_nvc_group` | multiclass | 8,027 | LFRDB ecological system / NVC group | |
| `nps_vmi_macrogroup`, `nps_vmi_group` | multiclass | 6,108 | NVC macrogroup / group | |
| `vegbench_formation`, `_division`, `_macrogroup`, `_group` | multiclass | 9,440 | USNVC level | published split, `val` unused |
| `bbs_occurrence` | multilabel | 12,934 route-years | 670 species, count > 0 | |
| `butterflies_occurrence` | multilabel | 265 sites | 387 species, any record | site level, year = mean survey year |
| `snapshot_usa_occurrence` | multilabel | 3,409 locations | 159 species (39 with >= 20 locations per split) | `SNAPSHOT_USA_eval` |
| `satbird_winter_occupancy` | multilabel | 40,514 hotspots (SatBird train + test; val unused) | 587 species (467 with >= 20 hotspots per split) | `SATBIRD_USA_winter_eval`; year 2022 |
| `blm_aim` | regression | 9,911 | 8 targets in groups cover_gap / height / richness (`datasets/BLM_AIM_eval/targets.csv`) | reported per target and per-group mean R2, not one mean; split by LMF PSU |
| `ofo_trees` | regression | 197 | `basal_area_m2ha`, `total_trees` | `datasets/OFO_trees/plots_w_als.gpkg` |

Splits are each dataset's stored spatial hold-out (`test_split`, or `split == test`); nothing is re-split.
SatBird encounter rate is not included (occupancy only); the class-set scenarios (all classes vs. >= 20 rows per split, `--min-counts`) share the same embeddings and tables.

## Design decisions

- **No row is dropped for the year.** The AEF year is the survey year clipped to 2017-2025, i.e. the closest
  year with imagery; if that year has no tile for the point, the nearest year that does (`aef_year` records the
  year used). Many surveys predate 2017 (all of LFRDB, ~78% NPS VMI, ~47% VegBench, ~22% BBS), so these use 2017
  imagery; `frac_year_clipped` is reported per task. Pooled labels use a representative year (butterflies: mean
  survey year; SnapShot: midpoint of first/last year; SatBird: 2022).
- **Pooling.** `disc` = mean of the valid pixels within 50 m of the point (matches the lidar probe's central 50 m
  disc), renormalised to unit length; `center` = the single pixel. Both are reported.
- **Probe.** The shared torch linear probe (`src/eagle_als/linear_probe.py`, since 2026-11-12): standardise on train,
  one `nn.Linear` fitted with L-BFGS, class-balanced softmax / per-target sigmoid / squared error, L2 penalty from
  1e2 to 1e-5 by 3-fold CV on train. (Before 2026-11-12: sklearn logistic regression / RidgeCV; those results are not
  comparable.) Multiclass classes are scored if they have >= 20 train and >= 5 test rows
  (`test_rows_scored_frac` says how much of the test set that covers); species if >= 20 positives in each split
  (1 for `satbird_winter_occupancy`). Rows with no embedding (masked pixels) are excluded and counted in `n_no_embedding`.
- Metrics: multiclass balanced accuracy, macro F1, accuracy (chance = 1/classes); multilabel mean AUROC and
  mean average precision (AP of a random ranking = `mean_prevalence`); regression R2, Spearman, RMSE per target.

## Handoff: run on Bridges-2

1. **Sync.** Needs the repo with `src/eagle_bench/`, `scripts/baseline_eval/`, and these `datasets/` inputs (they are
   built by `data_cleaning/`; several (SatBird, VegBench) are still untracked in git, so copy them; `datasets/raw/`
   is gitignored and not needed): `NLCD_eval`, `LFRDB_eval`,
   `NPS_VMI`, `VegBench_eval`, `BBS`, `butterflies`, `SNAPSHOT_USA_eval`, `SATBIRD_USA_winter_eval`,
   `BLM_AIM_eval`, `OFO_trees`. Check each exists (`ls`); load a task with
   `python -c "import sys; sys.path.insert(0,'src'); from eagle_bench.tasks import load_task; print(load_task('nlcd').df.shape)"`.
2. **Environment.** Needs `rasterio`, `pyproj`, `geopandas`, `pandas`, `pyarrow`, `scikit-learn`, `scipy`, `joblib`,
   `tabulate`. The `litept-gpu` env (`scripts/litePT/env.sh`) has geopandas/pandas/scipy but **not** rasterio or
   scikit-learn: either add them to `envs/litept-gpu/pixi.toml`, or install the repo's root `pixi.toml`
   environment (`linux-64` is a supported platform) on /ocean. Test: `python -c "import rasterio, sklearn"`.
3. **Check the network first.** On a compute node: `curl -sI https://data.source.coop/tge-labs/aef/v1/annual/aef_index.parquet | head -1`
   (needs HTTP 200). Use a node with internet access.
4. **Count, no download:** `python scripts/baseline_eval/01_extract_aef.py --count-only`. Expect 93,971 unique points,
   0 with no tile, ~6,800 files, ~33,400 blocks (~1 TB). The first call downloads the 80 MB index to `datasets/raw/aef/`.
5. **Small trial** (a few minutes; NLCD has ~900 points): `python scripts/baseline_eval/01_extract_aef.py --tasks nlcd --workers 16`
   then `python scripts/baseline_eval/02_linear_probe.py --tasks nlcd`.
6. **Full run:** `sbatch scripts/baseline_eval/extract_aef.sbatch` (RM-shared, 32 cores, 24 h; it also runs the probes
   at the end). Measured single-threaded here: ~17-25 s per 1024 x 1024 block; expect ~1-3 h with 32 threads on a
   fast link, and it resumes if cut off (rerun the same command; finished shards are skipped). If the throughput is
   far lower, raise `--workers`, or run per task (`--tasks ...`) in separate jobs.
7. **Results** appear in `scripts/baseline_eval/results/alphaearth/` (`summary.csv`, `per_target.csv`, `summary.md`).
   Commit those small files; leave `datasets/raw/aef/` (embeddings, ~100 MB) out of git. Then append a
   `PROMPT_ACTION_LOG.md` entry and update the working notes with the results table.

## Checks the receiving agent should do

- **Orientation.** The AEF COGs are bottom-up (row 0 at the southern edge); `aef.locate` computes rows from
  `utm_south` with +10 m rows, which matches the file's geotransform, but it has not been validated against Earth
  Engine. Spot-check ~5 points: `ee.Image('GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL')` filtered to the year, sampled at the
  point, should have cosine similarity ~1 with the `c00..c63` values (small differences from quantisation).
- Each stored embedding should have unit norm (`n_valid_disc` is 81 for a full 50 m disc). Points with
  `n_valid_disc == 0` (water or no imagery) are NaN and excluded from scoring; report how many per task.
- Sanity: random embeddings give chance-level scores (verified); AEF should beat chance on every task, with the
  largest gains on land cover (NLCD, VegBench formation/division).

## Local test numbers

Two OFO points, one block: `aef.extract` took 24 s on a laptop; embeddings had norm 1.0, 81 valid pixels in the disc, and
centre-vs-disc cosine 0.986. These are the only real AEF values extracted so far, so there are no probe results yet.
