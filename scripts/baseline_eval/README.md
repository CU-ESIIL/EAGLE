# Baseline benchmark: frozen features + linear probe

This folder scores existing feature sets (satellite, aerial-image and location embeddings; standard lidar metrics; a
published lidar encoder) on the EAGLE evaluation tasks. The scores are the reference that the EAGLE lidar encoder
has to beat. Reusable code is in [`src/eagle_bench/`](../../src/eagle_bench/README.md); the scripts here wire it
together. **Current progress, results and open questions: [`benchmarking_working_doc.md`](../../benchmarking_working_doc.md).**

## Benchmark design

- **Tasks.** Ecological field datasets, each a table of labelled locations in the contiguous US matched to a 3DEP
  airborne lidar collection made within 3 years of the survey (the rule in
  [`data_cleaning/DATASET_INGESTION.md`](../../data_cleaning/DATASET_INGESTION.md)). Every table is registered in
  [`datasets/registry.yaml`](../../datasets/registry.yaml) (paths, columns, split, radius). Pre-training never samples
  within 500 m of a registered site. Loaders: `eagle_bench.tasks` (`load_task(name)`). There are 15 tasks from 10 datasets,
  of three kinds:
  - multiclass: vegetation or land-cover class; scored by balanced accuracy (also macro F1, accuracy);
  - multilabel: species occurrence or occupancy, one binary target per species; scored by mean AUROC (also mean AP);
  - regression: plot measurements; scored by R2 per target (also Spearman, RMSE). BLM AIM reports a mean R2 per
    target group, never one mean over all its targets.
- **Splits.** Each dataset's stored train/test split, never re-split here. Usually it is a spatial hold-out: whole
  0.25° blocks go to test (`eagle_als.splits`, test share 0.5). Exceptions: VegBench uses its published split, SatBird
  keeps its own split, and BLM AIM splits by sampling unit (PSU). Validation splits, where they exist, are not used.
- **Class-set scenarios** (`--min-counts`, default 20 and 1). A class or species is scored only if it has at least
  this many rows in both train and test: 20 gives the stable classes, 1 gives all classes. Regression tasks run once.
- **Area per location (radius).** Every table has an analysis radius in the registry (the plot radius for plot
  surveys, else a value chosen per dataset, default 50 m). Area-based features (NAIP, lidar) are pooled over a disc
  of that radius. Point features (AlphaEarth centre pixel, location, SatCLIP) use the point. Lidar features are capped at
  the cached cookie's 100 m radius (`eagle_bench.tasks.lidar_radius`), so on BBS (150 m) and SatBird (300 m) lidar sees
  a smaller area than NAIP.
- **Probe.** One probe for every feature set: `eagle_als.linear_probe`, a single torch `nn.Linear` on standardized
  features, fitted with full-batch L-BFGS. Loss: class-balanced softmax (multiclass), per-target sigmoid (multilabel),
  squared error (regression). The L2 penalty (1e2 to 1e-5) is chosen by 3-fold CV on train. The pre-training
  evaluation uses the same probe. A gradient-boosting probe for the lidar metrics is planned.
- **Missing features.** Rows without a feature vector (no cached cookie, empty lidar disc, masked pixel, outside NAIP)
  are dropped from both train and test for that feature set and counted in `n_no_embedding`. Feature sets are
  therefore scored on slightly different row subsets; check `n_no_embedding` before comparing small differences. NaN
  features in rows that do have a vector are filled with the train median.
- **Lidar input.** One cached 100 m-radius cookie per site (`als_site_id`), read from the 3DEP EPT with noise classes
  7/18 removed and height above ground added (`eagle_als.fetch`, `eagle_als.cache`). Cookies at collection edges may be
  partly or wholly empty (QC: `10_cookie_qc.py`; see Known data issues in the working doc).

## Tasks

Row counts are train / test rows that have a label (from the AlphaEarth probe; lidar-based features cover fewer rows).
Radius: registry radius, with the lidar radius in brackets where it is capped.

| task | dataset (details) | kind | train / test | target | radius (m) |
|---|---|---|---|---|---|
| `nlcd` | NLCD 2021 accuracy-assessment points ([README](../../datasets/NLCD_eval/README.md)) | multiclass | 443 / 449 | NLCD Level II class (15; 8 with >= 20 per split), class-balanced subset | 15 |
| `lfrdb_ecosys` | LANDFIRE Reference Database plots ([README](../../datasets/LFRDB_eval/README.md)) | multiclass | 4,041 / 3,986 | ecological system (112; 22) | 50 |
| `lfrdb_nvc_group` | same | multiclass | 4,041 / 3,985 | NVC group (114; 27) | 50 |
| `nps_vmi_macrogroup` | NPS Vegetation Mapping Inventory plots ([README](../../datasets/NPS_VMI/README.md)) | multiclass | 3,441 / 2,667 | NVC macrogroup (57; 24) | 30 |
| `nps_vmi_group` | same | multiclass | 3,441 / 2,667 | NVC group (96; 23) | 30 |
| `vegbench_formation` | VegBench survey plots ([cleaning README](../../data_cleaning/vegbench/README.md)) | multiclass | 6,163 / 3,277 | USNVC formation (16; 11) | 50 |
| `vegbench_division` | same | multiclass | 6,163 / 3,277 | USNVC division (21; 16) | 50 |
| `vegbench_macrogroup` | same | multiclass | 6,163 / 3,277 | USNVC macrogroup (38; 27) | 50 |
| `vegbench_group` | same | multiclass | 6,163 / 3,277 | USNVC group (73; 41) | 50 |
| `bbs_occurrence` | North American Breeding Bird Survey route-years ([notebooks](../../data_cleaning/bbs/)) | multilabel | 6,450 / 6,484 | 670 species, count > 0 | 150 (lidar 100) |
| `butterflies_occurrence` | butterfly count sites ([notebook](../../data_cleaning/butterflies/)) | multilabel | 136 / 129 | 387 species, any record at the site | 50 |
| `snapshot_usa_occurrence` | SnapShot USA camera-trap locations ([README](../../datasets/SNAPSHOT_USA_eval/README.md)) | multilabel | 1,595 / 1,814 | 159 species occupancy | 100 |
| `satbird_winter_occupancy` | SatBird eBird hotspots, US winter ([README](../../datasets/SATBIRD_USA_winter_eval/README.md)) | multilabel | 34,327 / 6,187 | 587 species occupancy | 300 (lidar 100) |
| `blm_aim` | BLM AIM Landscape Monitoring Framework plots ([README](../../datasets/BLM_AIM_eval/README.md)) | regression | 4,962 / 4,949 | 8 targets in groups cover_gap, height, richness | 22.9 |
| `ofo_trees` | Open Forest Observatory field plots ([notebook](../../data_cleaning/ofo/)) | regression | 146 / 51 | basal area (m²/ha), tree count | 30 |

BBS, butterflies and OFO trees have no dataset README yet; their ingestion is in the linked notebooks. VegBench is
documented in its cleaning README. The OFO targets are under review (working doc, open questions).

## Baseline feature sets

| feature set | input | dim | area | script | results |
|---|---|---|---|---|---|
| AlphaEarth Foundations | annual satellite embedding, centre pixel | 64 | point | `01_extract_aef_ee.py` | `results/alphaearth_center/` |
| Location (RFF) | lat/lon | 192 | point | `06_location_baseline.py` | `results/location_rff/` |
| SatCLIP L10 / L40 | lat/lon | 256 | point | `08_satclip_probe.py` | `results/satclip_l10/`, `satclip_l40/` |
| Clay v1.5 NAIP | aerial-image chip embeddings | 1024 | task disc | `09_fetch_naip_clay.py` | `results/naip_clay/` |
| ForPT | 3DEP point cloud (xyz) | 1008 | task disc, ≤ 100 m | `04_embed_forpt.py` | `results/forpt/` |
| lidR stdmetrics (+ terrain) | 3DEP point cloud | 56 + 8 | task disc, ≤ 100 m | `05_lidr_metrics.py` | not probed yet |

- **AlphaEarth Foundations (AEF)** (Google DeepMind, 2025): 64-d annual embeddings at 10 m, trained on Sentinel-1/2,
  Landsat, GEDI, DEM, climate and geotagged text; dataset `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`. Sampled at each point
  through Earth Engine (project `eagle-lidar`). Year = survey year clipped to 2017-2025, so pre-2017 surveys use 2017
  imagery; `frac_year_clipped` is reported per task. How much of its score is geography is still open (diagnostics
  plan in the working doc). `01_extract_aef.py` is
  an alternative that reads the public COGs on Source Cooperative (about 1 TB for all tasks). It was used only to
  validate the Earth Engine values on NLCD (cosine similarity median 1.000; `results/alphaearth/`).
- **Location, random Fourier features**: the point on the unit sphere projected on 32 random directions at each of the
  10, 30, 100, 300, 1,000 and 3,000 km scales, `cos(w·xyz + b)` (192 features). It measures how much of a task is predictable from position alone under
  the same split. Any other feature set's margin over this baseline is what it adds beyond geography.
- **SatCLIP** (Klemmer et al. 2023, [microsoft/satclip](https://github.com/microsoft/satclip)): a location encoder
  trained contrastively against Sentinel-2 images; L10 and L40 are the spherical-harmonic degrees (coarse vs fine).
  Official package and the Hugging Face checkpoints; input (lon, lat).
- **Clay v1.5 NAIP**: precomputed Clay embeddings of 256 × 256 px NAIP chips (256 m at 1 m resolution, about 154 m
  at 60 cm), averaged over the task disc. Year = NAIP year nearest the survey year (2010-2021). Discs smaller than
  about 150 m return the chip under the point, which is not centred on it. Files are streamed and dropped; only the
  pooled vector per point is kept. Details: `src/eagle_bench/naip_clay.py` and the script's docstring.
  (`results/naip_clay_nlcd/` is an earlier NLCD-only trial.)
- **ForPT** (Yue et al. 2026, arXiv:2609.24787, [prs-eth/ForPT](https://github.com/prs-eth/ForPT)): a self-supervised LitePT-S encoder
  pretrained on dense forest scans (ALS/ULS/MLS). The frozen teacher backbone (`epoch_30.pth`) is applied as in ForPT's
  linear-probe configs: xyz only, centred, 5 cm grid, all five encoder stages up-cast, concatenated and averaged over
  points. 3DEP (2-30 pts/m², mostly not forest) is far from its training domain. Details: `src/eagle_bench/forpt.py`.
- **lidR stdmetrics** (Roussel et al. 2020): `lidR::stdmetrics` on height above ground in the task disc (`dz = 1`,
  `th = 2`), plus terrain from the ground points (2 m TIN DTM: mean and range of elevation, slope, northness,
  eastness, TRI, TPI) and `n_ground`. It is probed with and without the terrain columns. The stdmetrics include 13
  intensity metrics (`i*`) and the point count `n` / `area`, which depend on the collection (sensor, density); see the
  working doc for whether to exclude them. Script: `lidr_metrics.R`, called in batches by `05_lidr_metrics.py`.

## Running (NCSA Delta)

`$W = /work/hdd/bjud/sammlapp/benchmarking` (large data, never in git). Run from the repo root with
`PYTHONPATH=src`; environments are pixi envs under `envs/` (CLAUDE.md). Every script is resumable: rerun the same
command and finished items are skipped. The sbatch wrappers carry the settings of the last full run, so **run them
without extra arguments for the normal job**. Extra arguments go to the Python script and override the defaults.
Each wrapper's log is `$W/logs/<job-name>-<jobid>.out` and ends with `[<name>_delta] <date> done` when the script
returned without error (check `sacct -j <jobid>` too). The header of each file has the details.

| step | command (normal run) | output | finished when |
|---|---|---|---|
| site table | `python 03_lidar_sites.py --out $W/als_cache/sites.parquet` | `sites.parquet` | prints site counts |
| cookie cache | `BENCH=$W WORKERS=64 bash run_lidar_cache.sh --max-hours 7` (tmux) | `$W/als_cache/cookies` | manifest has no pending sites (`read_manifest(...).status.value_counts()`) |
| cookie QC | `10_cookie_qc.py --cache $W/als_cache --workers 28` | `qc_r50.parquet` | prints flagged counts |
| AlphaEarth | `01_extract_aef_ee.py --project eagle-lidar` | `$W/aef/points_ee` | prints per-task counts; rerun extracts nothing |
| Clay NAIP | `09_fetch_naip_clay.py --out $W/naip_clay --workers 16` | `$W/naip_clay/pooled/<task>.parquet` | prints per-task coverage |
| ForPT | `sbatch -p gpuA100x4 -t 16:00:00 embed_forpt_delta.sbatch` (task radii by default) | `$W/embeddings/forpt/r<R>_z` | log `forpt-embed-<job>.out` ends with `done` |
| lidR stdmetrics | `sbatch lidr_metrics_delta.sbatch` (task radii, 64 workers x batch 2) | `$W/features/lidr_stdmetrics/r<R>` | log `lidr-metrics-<job>.out` ends with `done`, no `batch ... failed` lines |
| probe | `sbatch probe_delta.sbatch <args>` (all tasks of one model per job) | `results/<model>/summary.*` | log `eagle-probe-<job>.out` ends with `done`; `summary.md` lists all tasks |
| combined table | `07_unified_summary.py` (also run by every probe) | `results/summary.md` | |

Probe arguments per feature set (`02_linear_probe.py`; location and SatCLIP have their own scripts, `06_` and `08_`):

    --points datasets/raw/aef/points_ee --pooling center --model alphaearth_center
    --naip-clay $W/naip_clay --model naip_clay
    --embeddings '$W/embeddings/forpt/r{radius}_z' --model forpt
    --embeddings '$W/features/lidr_stdmetrics/r{radius}' --model lidr_std_terrain
    --embeddings '$W/features/lidr_stdmetrics/r{radius}' --exclude "^terrain_|^n_ground$" --model lidr_std

`{radius}` is replaced by each task's lidar radius. `02_linear_probe.py` rewrites `results/<model>/summary.*` with
only the tasks it ran, so always run all tasks of a model together.

Radii: `04` and `05` default to `--radius-m task`. A numeric `--radius-m` computes that disc for every site into the
same `r<R>` dirs, so use it only for experiments and with a separate `--out`. After a registry radius changes, run
only the new radius with `--radii <R>`. Adding a dataset: site table, cookie cache, then each feature script; all of
them skip what is already done.

## Results

- Combined table: [`results/summary.md`](results/summary.md): one row per task and class set, one column per feature
  set and radius.
- Per feature set: `results/<model>/summary.md` (headline metrics, rows used, `n_no_embedding`), `summary.csv`, and
  `per_target.csv` (per class, species or regression target).
- The comparison, its interpretation and what is stale (e.g. `blm_aim` until its features are rerun at 22.9 m) are in
  the [working doc](../../benchmarking_working_doc.md).
