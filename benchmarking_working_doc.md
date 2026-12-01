# Baseline benchmarking: working doc

Claude: use this doc to keep notes and look for my feedback during this session.

Operational state (machines, environments, paths, commands to resume) is in `CLAUDE.md`; this doc holds decisions,
open questions, results and the dated log. Newest first in each log.

## Open questions for the user

- **Tiling vs capping for BBS (150 m) and SatBird (300 m)** in a later run (proposal below); this run caps at 100 m.
- **BBS now one row per route (2026-12-01)**: `bbs_occurrence` rows in the *light* tables are updated (light, with and without
  location); the *full* probe results, the comparison table and the Clay NAIP table below still show the old route-year task
  (12,934 rows) and are stale until the final full probes.

## Next steps

0. **BLM AIM rebuilt 2026-11-28** (9,911 rows: +678 from 2025; radius 22.9 m; 8 grouped targets). Its results below are
   stale (old 12 targets, 9,233 rows, 50 m). To refresh: cookies for the 678 new sites (`03_lidar_sites.py` +
   `run_lidar_cache.sh`); AEF points (`01_extract_aef_ee.py --tasks blm_aim`, resumable); Clay NAIP (`09_fetch_naip_clay.py`,
   new points only); ForPT and lidR at r22.9 (`--radii 22.9`); then probe `--tasks blm_aim` for every model.
0b. **OFO trees rebuilt 2026-11-29** (109 plots, one 30 m disc each, 8 grouped targets). Its results below are stale.
   All 109 plots were in the old table, so AEF, NAIP and cookies exist (3 cookies empty, 105 with lidR/ForPT r30
   features); no feature work needed. The probe jobs submitted 2026-11-29 11:40 (24766939-45, pending) load the registry
   when they start, so their ofo_trees rows will use the new table; check that, else rerun ofo_trees for every model.
1. lidR stdmetrics: done at r15/r30/r50/r100 (2026-11-25, job 24526193); r22.9 for blm_aim: 24766938 timed out at its
   30 min limit (5,868/8,914 cookies kept), resumed as 24782437 (1 h); probes with and without terrain, with and
   without location, queued after it (24782438/39 plain, 24782440/41 +loc).
   Then gradient boosting.
1b. **Gain beyond location** (`02_linear_probe.py --with-location`, 2026-11-29): submitted for alphaearth_center
   alphaearth_center (24766943) and naip_clay (24766944) **done**, committed 1282832; forpt (24766945) failed at blm_aim
   (no ForPT r22.9 embeddings): ForPT r22.9 embedding job 24782376, forpt+loc probe 24782442 queued after it; lidR
   probes above. When done: gains table in Results
   (`results/<model>+loc/gains.md`), then AEF + lidar the same way (`--base`, not written yet).
2. **Light probes done 2026-11-29** in interactive job 24782747 (Results). Batch copies 24782601-03 also ran (21:32,
   same config, same numbers). lidR light with blm_aim r22.9: **done** (24782604/05, 2026-11-30 03:26; committed
   afe3162; other tasks' numbers unchanged). Light table complete.
2a. **OFO light l2 tuning (user, 2026-11-30)**: batch job 24806293 (`light_retune_delta.sbatch --tasks ofo_trees`)
   tunes one l2 for ofo_trees on train rows (`14_tune_light_l2.py` -> `light_l2.yaml`), then reruns every light probe
   (features only, +loc, location). When done: check the l2 and the OFO numbers, refresh the light tables below, commit
   `results/light`, `results.html`, `light_l2.yaml`. Partial run in the GPU job (killed at its end): CV best l2
   AEF 1, NAIP 10 (vs the light default 1e-2).
2b. **Light gain beyond location done 2026-11-30** (interactive GPU job 24805434; Results). Full-probe gains for
   forpt / lidR still open (1b); with final data, rerun the full `--with-location` probes for every model.
3. ~~Compact the lidR feature shards~~ **done 2026-11-30**: one `part_00000.parquet` per radius (log below); loading
   r100 now takes < 1 s. Delete `$WORK/benchmarking/trash/lidr_stdmetrics_r*_shards_20261130` once a probe has run.
3b. **Data audit follow-ups (2026-11-30, log below)**: SatBird USA summer **ingested** (eval table in
   `datasets/SATBIRD_USA_summer_eval/`, on HF), **registered** as `satbird_summer` / task `satbird_summer_occupancy`
   (benchmark only: no in-training `eval_tasks` entry, user 2026-11-30). Features in progress (log 2026-11-30, second
   entry): Slurm jobs cookies 24805576 -> ForPT 24805579 + lidR 24805580 (afterany), NAIP 24805578. Check each log in
   `$WORK/benchmarking/logs/<name>-<job>.out`; resubmit the same command if one timed out (all resumable). AEF **done**
   2026-11-30 (36,257 new points, 72 s; every task point has an embedding). Then light probes `--tasks satbird_summer_occupancy` for every model. BBS and butterflies
   notebook-to-script cleanups: another agent on the user's machine (user, 2026-11-30). VegBench README written.
4. AlphaEarth diagnostics (plan at the end): deferred (user, 2026-11-29: not now).
5. Later: lidar-nuisance-only baseline (point density, year, quality level: are labels confounded with acquisition?),
   AEF + lidar metrics concatenated (does lidar add anything beyond the satellite embedding?).

## Decisions (user)

- **Light l2 per task for small tables** (2026-11-30): the user asked to tune ofo_trees' l2 and use it in the light
  probe: one value for all feature sets, chosen on train rows (3-fold CV x 5 seeds; minimizes the mean shortfall from
  each feature set's own best l2, over location, each set alone and location + each set). Stored in
  `scripts/baseline_eval/light_l2.yaml`, read by `probes.light_l2`; other tasks stay at 1e-2.
- **Light probe while data change** (2026-11-29): until tasks and features are final, probe with `02_linear_probe.py
  --light`: one fit at a fixed l2 = 1e-2 (no CV), all classes (min_count 1). Features only by default; the user asked
  for the light gain beyond location on 2026-11-30 (`--light --with-location` -> `results/light/<model>+loc/`).
  Results in `results/light/<model>/` and `results/light/summary.md`. The full probe (CV over 8 penalties, both class
  sets, gain beyond location) is for the final numbers.

- **OFO survey unit (2026-11-29):** one standardized 30 m disc per plot at the plot centre, metrics from the stem-mapped
  trees inside it; plots that cannot hold the disc are dropped. Consistent with the other tasks and removes the
  instability of tiny plots; whole-plot footprints may be considered later. Targets (trees >= 25.4 cm DBH): live,
  snag, conifer and hardwood basal area; QMD; large-tree (> 75 cm) and live-tree density; top height.

- **Radius (2026-11-12):** one radius per task for every area-based feature set (point-only ones, AEF centre pixel
  and location/SatCLIP, excepted), following the task's `radius` in `datasets/registry.yaml`; tables without one use
  the documented 50 m default.
- **Lidar capped at 100 m for this evaluation run (2026-11-12):** ForPT and lidR features use each task's registry
  radius capped at the cached cookie's 100 m (`eagle_bench.tasks.lidar_radius`): nlcd 15 m; nps_vmi, ofo_trees 30 m;
  lfrdb, vegbench, butterflies, blm_aim 50 m (default); snapshot_usa 100 m; **bbs 100 m (registry 150 m) and
  satbird_winter 100 m (registry 300 m) are capped**, so on those two tasks lidar sees a smaller area than Clay NAIP.
  Features are computed from the points in the disc only (crop, then embed / compute metrics). Output dirs per radius
  (`r15`, `r30`, `r50`, `r100`); the probe picks each task's with `--embeddings '<dir>/r{radius}...'`.
- **One linear probe for everything (2026-11-12):** `eagle_als.linear_probe`, a single torch `nn.Linear` on standardized
  features, full-batch L-BFGS from zero weights; class-balanced softmax (multiclass), per-target sigmoid BCE
  (multilabel), squared error on standardized targets (regression); NaN labels masked; `l2/2 ||W||^2` with l2 from
  1e2 to 1e-5 chosen by 3-fold CV on train (balanced accuracy / mean AUROC / mean R2). Consistency across experiments
  matters more than matching sklearn. Used by the benchmark (`eagle_bench.probes`) and the pre-training evaluation
  (`eagle_als.probe`, `probe_table`). Synthetic check vs sklearn: bal. acc. 0.510 vs 0.506, AUROC 0.925 vs 0.925,
  R2 0.962 vs 0.962.
- **Lidar derived metrics (2026-11-10):** `lidR::stdmetrics` (Roussel et al. 2020) on height above ground in the
  analysis disc, with and without a few terrain metrics (elevation, slope, aspect from ground points; TWI from a
  provider). No intensity, no GEDI simulation. Probes: linear and gradient boosting. `lidRmetrics` (Tompalski et al.)
  is a later candidate. Reason: standard feature sets over custom code.
- **lidR probe features (2026-11-29):** the stored lidR features include 13 intensity metrics (`i*`), `n` and `area`
  (`lidr_metrics.R` passes Intensity to `stdmetrics`). They are excluded at probe time, since intensity is uncalibrated
  across 3DEP collections and `n` mostly measures pulse density; no recompute. With terrain:
  `--exclude "^i|^n$|^area$"`; without: `--exclude "^i|^n$|^area$|^terrain_|^n_ground$"`. That leaves 41 stdmetrics
  (+ 8 terrain columns).
- **NAIP imagery (2026-11-11):** Clay v1.5 NAIP embeddings, averaged over a disc of the task's radius; nothing but the
  pooled vector per point is stored. DINOv3-Sat is a possible later option.
- **Official implementations (2026-11-11):** use the authors' code (ForPT, SatCLIP), cloned or installed outside the
  repo, rather than re-implementations.
- **Sites at collection edges (2026-11-12):** accepted and documented, not rematched (see Known data issues).
- **BLM AIM targets and reporting (2026-11-28):** 8 targets in 3 groups, chosen in `data_cleaning/blm_aim/targets.yaml`:
  cover_gap (TotalFoliarCover, AH_ShrubCover, AH_SagebrushCover, GapCover > 1 m), height (Hgt_Woody, Hgt_Shrub,
  Hgt_Herbaceous), richness (NumSpp_Total). Reported per target and as mean R2 per group (`r2__<group>`), never one mean
  over all targets. Radius 22.9 m = the plot radius. The PSU split is kept.

## Proposal: lidar embeddings for radii above 100 m (Claude, 2026-11-12, for review)

The cache holds 100 m-radius cookies; ForPT / lidR / QC currently cut a fixed 50 m disc from them. lidR metrics on a
larger disc only need more points (download). The point encoders (ForPT, EAGLE) are trained on 100 m cookies, so a
300 m area in one pass is out of distribution and ~9x the memory. Proposal:

1. The unit of embedding is always a training-sized cookie (100 m radius); centres on a square grid of spacing s over
   the task disc (s = 100 m: every point within 71 m of its nearest centre, so >= ~30 m of context).
2. Each point takes the up-cast encoder features (concatenated stage features of the voxels it belongs to; no decoder
   needed, this is what the cookie mean already pools) from its nearest-centre cookie (square cells).
3. Mean over points per 5 m cell, then over the cells inside the exact disc (area weighting instead of point-density
   weighting; no partial-square weights).

For radius <= ~30 m this is one centred cookie, as now. Cost for SatBird at 300 m: ~35-40 cookies/site, ~1.5 M passes,
~75 GPU-h at the measured 5.5 cookies/s (over the 30 GPU-h threshold; s = 141 m halves it), and the 400 m read around
each site is several TB, so it would stream (fetch, embed, keep only the pooled vector) like the NAIP fetch.
Suggested order: ForPT / lidR now at min(task radius, 100 m) from the existing cache (13 of 15 tasks exact, BBS and
SatBird labelled as capped); then the tiled path for BBS and SatBird, first checked on SnapShot (100 m: one cookie vs
tiles).

## Proposal: OFO features on the whole plot footprint (Claude, 2026-11-29, for review)

Labels stay whole-plot per-hectare summaries (DBH >= 25.4 cm basis); every feature set is computed on the same plot
polygon instead of a disc. Lidar cookies are UTM-centred on the site (`eagle_als.fetch`), so the polygon is projected to
the cookie's UTM zone and shifted by the centre: lidR metrics use the points inside it; encoders (ForPT, our LitePT)
run on the full cookie as context and mean-pool only the points inside the polygon; AlphaEarth averages the 10 m pixels
inside it; NAIP Clay chips (154-256 m) stay as they are. Generic form: an optional footprint geometry per eval row,
falling back to the registry radius disc; features keyed by site + footprint instead of site + radius.
182 of 197 matched plots lie inside their 100 m cookie; 15 need a larger cookie (STEF2018 8 up to 226 m, JLHZ2019 3,
SJGEO2018, EP2018, SSMT2024 1 each). One Eshom2020 polygon is 20.8 km from its plot coordinates (data error).
Plot area 0.02-4 ha stays: report results by plot size class, consider area weights in the probe.

## Feature sets

| model | input | dim | state |
|---|---|---|---|
| AlphaEarth (AEF) | annual embedding, centre pixel (Earth Engine) | 64 | **done** (torch probe) |
| Location (RFF) | lat/lon, random Fourier features at several km scales | | **done** (torch probe) |
| SatCLIP L10 / L40 | lat/lon, official package + Hugging Face checkpoints | 256 | **done** (torch probe) |
| Clay v1.5 NAIP | NAIP chip embeddings averaged over the task disc | 1024 | **done** (results below) |
| ForPT | 3DEP cookie, task disc (<= 100 m), frozen LitePT-S teacher | 1008 | embedded at all radii (r15 875, r30 6,061, r50 25,227, r100 51,533); probe not run |
| lidR stdmetrics | 3DEP cookie, HAG in the task disc (+ 7 terrain columns) | 56 (+7) | computed at r15 875, r30 6,061, r50 24,171, r100 51,533 (job 24526193, 2026-11-25); blm_aim r22.9 not yet; probe not run |

Notes per model:

- **AlphaEarth:** trained on Sentinel-1/2, Landsat, GEDI, DEM, climate and geotagged text. Year = survey year clipped to
  2017-2025. Validated against the COG files (cosine median 1.000). Points on Delta: `$WORK/benchmarking/features/alphaearth`
  (features dir, log 2026-11-30).
- **ForPT** (`prs-eth/ForPT`, `epoch_30.pth`, LitePT-S 12.4M params): the teacher backbone loads into EAGLE's vendored
  LitePT with every key matching. Recipe from ForPT's linear-probe configs: xyz only, CenterShift, 5 cm grid, all 5
  encoder stages up-cast and concatenated, mean over points. Domain gap: pretrained on dense forest scans (ALS/ULS/MLS);
  3DEP is 2-30 pts/m² and mostly not forest, so expect it to do best on forest-structure tasks.
- **Clay NAIP:** one 1024-d embedding per non-overlapping 256x256 px chip: 256 m at 1 m NAIP (2010-2017), ~154 m at
  60 cm (2016+). Discs below ~150 m return the chip under the point, not centred on it. Year = NAIP year nearest the
  survey year (clipped to 2010-2021). File of a point = arithmetic on lat/lon (USGS quarter-quads), no STAC search.
  Code: `src/eagle_bench/naip_clay.py`, `scripts/baseline_eval/09_fetch_naip_clay.py`.

## Results

### Light probe, all models (2026-11-29, interactive job 24782747)

One fit per task at l2 = 1e-2, all classes, features only (decision below). Tables:
`scripts/baseline_eval/results/light/summary.md` (task scores, blm_aim and ofo_trees per target) and
`results/light/per_target.md` (per-target spread: full per-target table for tasks with <= 16 targets; for the others
quartiles of per-class F1 / per-species AUROC and the 3 best and worst targets with >= 10 positive test rows).
lidR columns from the batch light probes 24782604/05 (2026-11-30, all tasks incl. blm_aim at r22.9).

| task (score) | AEF centre | NAIP Clay | ForPT | lidR + terrain | lidR | location RFF |
|---|---|---|---|---|---|---|
| nlcd (bal_acc) | **0.591** | 0.469 | 0.233 | 0.332 | 0.280 | 0.188 |
| lfrdb_ecosys (bal_acc) | **0.244** | 0.124 | 0.106 | 0.102 | 0.062 | 0.106 |
| lfrdb_nvc_group (bal_acc) | **0.221** | 0.122 | 0.105 | 0.090 | 0.063 | 0.114 |
| nps_vmi_macrogroup (bal_acc) | **0.372** | 0.253 | 0.209 | 0.251 | 0.136 | 0.173 |
| nps_vmi_group (bal_acc) | **0.353** | 0.230 | 0.164 | 0.161 | 0.117 | 0.113 |
| vegbench_formation (bal_acc) | **0.414** | 0.300 | 0.239 | 0.185 | 0.146 | 0.162 |
| vegbench_division (bal_acc) | **0.433** | 0.293 | 0.257 | 0.209 | 0.143 | 0.169 |
| vegbench_macrogroup (bal_acc) | **0.344** | 0.249 | 0.191 | 0.215 | 0.122 | 0.181 |
| vegbench_group (bal_acc) | **0.293** | 0.193 | 0.150 | 0.151 | 0.084 | 0.125 |
| bbs_occurrence (auroc) | **0.897** | 0.838 | 0.698 | 0.762 | 0.718 | 0.857 |
| butterflies_occurrence (auroc) | 0.734 | 0.725 | 0.529 | 0.585 | 0.531 | **0.779** |
| snapshot_usa_occurrence (auroc) | **0.771** | 0.694 | 0.655 | 0.725 | 0.696 | 0.746 |
| satbird_winter_occupancy (auroc) | **0.925** | 0.912 | 0.791 | 0.808 | 0.724 | 0.893 |
| blm_aim (r2) | **0.481** | 0.390 | 0.173 | 0.210 | 0.114 | 0.227 |
| ofo_trees (r2) | 0.213 | -0.218 | 0.266 | **0.610** | 0.516 | -0.374 |

Observations (light probe; not final numbers):
- AEF is best on every classification task, on 3 of 4 occurrence tasks and on blm_aim; NAIP Clay second. ForPT and
  the lidR metrics are near the location-only baseline on the vegetation-class tasks and below it on occurrence.
- Location alone beats every feature set on butterflies (AUROC 0.78) and beats NAIP/ForPT/lidR on BBS: occurrence
  tasks are largely geography under this split.
- lidR with terrain >> without on every task (e.g. nps_vmi_macrogroup 0.25 vs 0.14). `terrain_elev_mean` is absolute
  elevation, a geographic proxy; the "+terrain" gain is partly location, not structure.
- **Lidar wins where structure is the target.** OFO: lidR+terrain mean R2 0.61 (live BA 0.77, conifer BA 0.81, top
  height 0.77) vs AEF 0.21; ForPT best on large-tree density (0.69) and QMD (0.67, AEF 0.01). blm_aim: ForPT best on
  woody height (R2 0.55 vs AEF 0.46), poor on cover; the lidR metrics are the same (woody height 0.55, 0.56 with
  terrain) and also poor on cover (lidR 0.03-0.05, +terrain 0.13-0.25, below location alone 0.16-0.38) and on
  herbaceous height (<= 0.07). The 22.9 m AIM plots are sparse shrubland, where 3DEP returns little cover signal.
  OFO has only 22 test plots.
- **OFO with the light probe is unreliable for wide features**: 86 training plots and a fixed l2 give strongly
  negative R2 (NAIP 1024-d: snag BA -0.99; location top height -1.85). OFO needs the CV-tuned l2 (full probe).
- BBS per species (AUROC; route-level table, 2026-12-01): AEF median 0.93 (q10 0.74), NAIP 0.88 (0.67), ForPT 0.72 (0.49). The
  examples that follow come from the earlier route-year table and were not rechecked. Low for all feature sets: wide-ranging
  or water/raptor species (Turkey Vulture 0.42-0.49, Osprey, Bald Eagle); high: range-restricted species
  (Olive Sparrow, Lucy's Warbler) and, for ForPT, wet-forest species (Pacific Wren 0.97, Varied Thrush 0.95).

### Light probe: gain beyond location (2026-11-30, interactive GPU job 24805434)

`02_linear_probe.py --features <m> --light --with-location`: location alone (192 RFF), features alone and both, all at
l2 = 1e-2, on the rows with features. Gain = both - location; 95% cluster-bootstrap interval (0.25 degree cells of test
rows, 500 replicates); **bold** = interval above zero. Files: `results/light/<model>+loc/gains.md`; interactive:
`results/results.html`, Light view, "Gain over location". Location = location-alone score on AEF's rows.

| task (metric) | location | AEF centre | NAIP Clay | ForPT | lidR + terrain | lidR |
|---|---|---|---|---|---|---|
| nlcd (bal_acc) | 0.188 | **+0.356 [+0.30, +0.42]** | **+0.285 [+0.24, +0.34]** | **+0.096 [+0.05, +0.14]** | **+0.069 [+0.02, +0.12]** | **+0.073 [+0.03, +0.12]** |
| lfrdb_ecosys (bal_acc) | 0.106 | **+0.157 [+0.12, +0.19]** | **+0.056 [+0.03, +0.09]** | **+0.055 [+0.02, +0.09]** | **+0.061 [+0.04, +0.10]** | **+0.042 [+0.02, +0.08]** |
| lfrdb_nvc_group (bal_acc) | 0.114 | **+0.099 [+0.07, +0.13]** | **+0.045 [+0.02, +0.07]** | **+0.025 [+0.01, +0.06]** | **+0.058 [+0.04, +0.10]** | **+0.040 [+0.01, +0.08]** |
| nps_vmi_macrogroup (bal_acc) | 0.173 | **+0.170 [+0.13, +0.23]** | **+0.084 [+0.04, +0.13]** | **+0.087 [+0.05, +0.14]** | **+0.105 [+0.08, +0.17]** | **+0.050 [+0.03, +0.10]** |
| nps_vmi_group (bal_acc) | 0.113 | **+0.177 [+0.15, +0.23]** | **+0.100 [+0.06, +0.15]** | **+0.100 [+0.08, +0.14]** | **+0.115 [+0.08, +0.16]** | **+0.096 [+0.06, +0.13]** |
| vegbench_formation (bal_acc) | 0.162 | **+0.220 [+0.15, +0.28]** | **+0.134 [+0.09, +0.19]** | **+0.101 [+0.05, +0.17]** | **+0.091 [+0.06, +0.14]** | **+0.061 [+0.05, +0.09]** |
| vegbench_division (bal_acc) | 0.170 | **+0.217 [+0.17, +0.28]** | **+0.130 [+0.09, +0.18]** | **+0.115 [+0.07, +0.17]** | **+0.115 [+0.08, +0.16]** | **+0.061 [+0.04, +0.09]** |
| vegbench_macrogroup (bal_acc) | 0.181 | **+0.142 [+0.11, +0.18]** | **+0.085 [+0.04, +0.12]** | **+0.074 [+0.05, +0.11]** | **+0.063 [+0.04, +0.09]** | **+0.035 [+0.02, +0.06]** |
| vegbench_group (bal_acc) | 0.125 | **+0.148 [+0.11, +0.17]** | **+0.072 [+0.03, +0.11]** | **+0.078 [+0.06, +0.11]** | **+0.084 [+0.06, +0.11]** | **+0.043 [+0.02, +0.07]** |
| bbs_occurrence (mean_auroc) | 0.857 | **+0.039 [+0.03, +0.04]** | **+0.029 [+0.02, +0.03]** | -0.005 [-0.01, +0.00] | **+0.011 [+0.01, +0.02]** | **+0.012 [+0.01, +0.02]** |
| butterflies_occurrence (mean_auroc) | 0.779 | -0.006 [-0.02, +0.01] | +0.010 [-0.00, +0.03] | -0.044 [-0.07, -0.02] | -0.025 [-0.04, -0.00] | -0.030 [-0.05, -0.01] |
| snapshot_usa_occurrence (mean_auroc) | 0.746 | **+0.008 [+0.00, +0.03]** | -0.030 [-0.05, +0.00] | -0.055 [-0.07, -0.02] | +0.009 [-0.00, +0.03] | +0.014 [-0.00, +0.03] |
| satbird_winter_occupancy (mean_auroc) | 0.893 | **+0.037 [+0.03, +0.04]** | **+0.037 [+0.03, +0.04]** | **+0.012 [+0.01, +0.02]** | **+0.018 [+0.02, +0.02]** | **+0.014 [+0.01, +0.02]** |
| blm_aim (mean_r2) | 0.223 | **+0.278 [+0.26, +0.30]** | **+0.195 [+0.17, +0.21]** | **+0.107 [+0.09, +0.12]** | **+0.128 [+0.11, +0.15]** | **+0.080 [+0.06, +0.10]** |
| ofo_trees (mean_r2) | -0.377 | +0.138 [-13.78, +0.98] | +0.257 [-11.03, +1.49] | +0.745 [-15.98, +1.89] | +0.719 [-21.69, +2.57] | +0.638 [-13.05, +2.02] |

Observations (light, not final):
- Every feature set adds beyond location on all 9 vegetation-class tasks and blm_aim; AEF adds most everywhere
  (+0.10 to +0.36 bal. acc.; blm_aim +0.28 R2). The lidar sets add +0.03 to +0.12 bal. acc. on the vegetation classes,
  about as much as NAIP Clay there; lidR + terrain adds more than lidR alone (terrain carries elevation).
- Occurrence: small gains on BBS and SatBird for all but ForPT (AEF and NAIP +0.04 AUROC on SatBird); on butterflies
  nothing adds and ForPT / lidR make it worse (fixed-l2 overfitting on a small table); Snapshot USA only AEF (+0.008).
- ofo_trees: intervals are meaningless (22 test plots in few cells: a bootstrap R2 on 2-3 resampled cells explodes);
  location alone is R2 -0.38 at the fixed l2. Use the full probe for OFO.
- Fixed-l2 caveat: the block weights (1/sqrt(d) per block) were rescaled for the light probe, see the log.

### Comparison, torch probe (test split, min_count=20)

Combined table: `scripts/baseline_eval/results/summary.md` (`07_unified_summary.py`); per model
`results/<model>/summary.md`. AEF, location and SatCLIP use the centre point; Clay NAIP and ForPT the task disc (ForPT
capped at 100 m). lidR to add.

| task | metric | AlphaEarth | location RFF | SatCLIP L10 | SatCLIP L40 | Clay NAIP | ForPT |
|---|---|---|---|---|---|---|---|
| nlcd | bal. acc. | **0.738** | 0.306 | 0.402 | 0.396 | 0.606 | 0.415 |
| lfrdb_ecosys | bal. acc. | **0.571** | 0.283 | 0.244 | 0.220 | 0.370 | 0.381 |
| lfrdb_nvc_group | bal. acc. | **0.437** | 0.146 | 0.179 | 0.198 | 0.264 | 0.289 |
| nps_vmi_macrogroup | bal. acc. | **0.466** | 0.271 | 0.245 | 0.285 | 0.365 | 0.297 |
| nps_vmi_group | bal. acc. | **0.577** | 0.197 | 0.272 | 0.305 | 0.395 | 0.366 |
| vegbench_formation | bal. acc. | **0.519** | 0.227 | 0.236 | 0.237 | 0.412 | 0.373 |
| vegbench_division | bal. acc. | **0.462** | 0.188 | 0.180 | 0.211 | 0.382 | 0.353 |
| vegbench_macrogroup | bal. acc. | **0.404** | 0.144 | 0.170 | 0.166 | 0.330 | 0.258 |
| vegbench_group | bal. acc. | **0.344** | 0.116 | 0.148 | 0.140 | 0.237 | 0.229 |
| bbs_occurrence | mean AUROC | **0.895** | 0.858 | 0.870 | 0.860 | 0.863 | 0.718 |
| butterflies_occurrence | mean AUROC | 0.664 | **0.715** | 0.704 | **0.715** | 0.683 | 0.570 |
| snapshot_usa_occurrence | mean AUROC | **0.806** | 0.761 | 0.727 | 0.760 | 0.752 | 0.680 |
| satbird_winter_occupancy | mean AUROC | **0.927** | 0.897 | 0.901 | 0.905 | 0.915 | 0.802 |
| blm_aim (stale: old 12 targets, 9,233 rows, 50 m) | mean R2 | **0.511** | 0.192 | 0.169 | 0.231 | 0.458 | 0.246 |
| ofo_trees | mean R2 | **0.295** | 0.291 | -0.026 | 0.243 | 0.249 | 0.267 |

AlphaEarth is best on 14 of 15 tasks; on butterflies, location alone beats every image embedding. Location-only is
close to AEF on the bird/mammal occurrence tasks (AUROC within 0.03-0.05) and on OFO, far below it on the vegetation
classifications. Compared with the old sklearn probes most scores moved by a few hundredths either way (AEF NLCD 0.751
-> 0.738; SatCLIP L40 lfrdb_ecosys 0.290 -> 0.220), the exception being location RFF on OFO (-0.004 -> 0.291).

ForPT (frozen 3DEP cookies, 2026-11-25) is the weakest feature set on the occurrence tasks (AUROC 0.68-0.80, below
location alone, which it does not see) and on NLCD, but beats location and SatCLIP on every vegetation classification
and beats Clay NAIP on the two LFRDB tasks; on OFO trees (0.267) it is behind AEF and location (0.295, 0.291). Structure alone carries vegetation-type
signal but no geography.

### Clay NAIP, all tasks (torch probe, 2026-11-12)

`scripts/baseline_eval/results/naip_clay/summary.md`.

| task | radius | metric | score | chance / prevalence |
|---|---|---|---|---|
| nlcd | 15 m | bal. acc. | 0.606 | 0.125 |
| lfrdb_ecosys | 50 m* | bal. acc. | 0.370 | 0.045 |
| lfrdb_nvc_group | 50 m* | bal. acc. | 0.264 | 0.037 |
| nps_vmi_macrogroup | 30 m | bal. acc. | 0.365 | 0.042 |
| nps_vmi_group | 30 m | bal. acc. | 0.395 | 0.043 |
| vegbench_formation | 50 m* | bal. acc. | 0.412 | 0.091 |
| vegbench_division | 50 m* | bal. acc. | 0.382 | 0.062 |
| vegbench_macrogroup | 50 m* | bal. acc. | 0.330 | 0.037 |
| vegbench_group | 50 m* | bal. acc. | 0.237 | 0.024 |
| bbs_occurrence (163 spp.) | 150 m | mean AUROC / AP | 0.863 / 0.197 | AP 0.037 |
| butterflies_occurrence (51 spp.) | 50 m* | mean AUROC / AP | 0.683 / 0.577 | AP 0.408 |
| snapshot_usa_occurrence (37 spp.) | 100 m | mean AUROC / AP | 0.752 / 0.287 | AP 0.128 |
| satbird_winter_occupancy (467 spp.) | 300 m | mean AUROC / AP | 0.915 / 0.483 | AP 0.109 |
| blm_aim (12 targets) | 50 m* | mean R2 | 0.458 | |
| ofo_trees (2 targets) | 30 m | mean R2 | 0.249 | |

\* no radius in the registry, 50 m default (no effect for Clay below ~130 m). NAIP years were clipped to 2021 for all
SatBird rows, 67% of OFO and 45% of LFRDB. 87,298 of 87,749 points have an embedding (451 touch no NAIP cell, 350 of
them LFRDB plots, probably outside CONUS). OFO needed the strong end of the l2 grid (l2 0.1 gave R2 -1.2).

## Known data issues

Details and paths in `CLAUDE.md` (Known data issues).

- **Noise points:** the old PDAL filter `Classification![7:7],Classification![18:18]` dropped nothing (PDAL ORs ranges
  on one dimension). Fixed 2026-11-12 with `eagle_als.fetch.NOISE_FILTER` (`filters.expression`), also used by the
  pre-training data code and `scripts/3dep/dataset.py`. Most of the Delta cache was fetched before the fix, so the
  feature scripts keep dropping classes 7/18.
- **Sites at collection edges:** matching uses footprint polygons, which are coarser than the point clouds, so a site
  can get a cookie with points on one side only or none in the disc. `10_cookie_qc.py` flags cookies with fewer than
  50% of the 3DEP minimum points (QL0/1 8, QL2 2, QL3/unknown 0.5 pulses/m² x disc area): 1,702 of 82,160 (SatBird
  3.2%, others <= 1.5%), 436 with an empty disc. 1,263 of the flagged cover < 50% of the disc's 5 m cells (edges);
  208 cover >= 90% but are sparse (mostly open water, a real signal), so flagged cookies are not dropped automatically.
  Empty discs give no ForPT / lidR features (`n_no_embedding` in the probe).
- **OFO trees (review 2026-11-28; fixed 2026-11-29 by the rebuild, `data_cleaning/ofo/`):** FOCAL2020's 10 plots have no DBH, so `basal_area_m2ha` = 0 (a
  placeholder scored as a true zero) and `total_trees` is NaN. `total_trees` and `trees_s1..s7` are raw counts:
  Spearman 0.83 between `total_trees` and plot area (0.02-4 ha), and the minimum DBH ranges 0-25.4 cm by project, so
  small size classes are missing, not zero, for most plots. The 14 Cambria2021 hyperplots are two rows per centre
  (nested plots for small and large trees) with the same cookie and different labels. Test = provider flag: 24 of 51
  test plots are Eshom2020 (0.04 ha plots), Cambria2021 has none. Location RFF matches AEF on OFO (R2 0.291 vs 0.295).
- **BLM AIM GapCover zeros (fixed 2026-11-28):** 2,115 of 24,024 plot visits have no canopy-gap records but GapCover
  = 0 in `I_Indicators` (some with 0% foliar cover). Set to NaN, flag `canopy_gap_records`. GapCover uses the NRI
  `canopy` gap type (any plant, trees and annuals included, gaps >= 1 ft), verified against the raw intervals.
- Open water and some urban cookies have no ground points: terrain metrics NaN, lidR `zentropy` NA on flat cookies;
  the probe fills NaNs with the train median.

## Log

### 2026-12-01 (NCSA Delta)

- **Dataset overview page** (user request; an earlier one was never built): `scripts/baseline_eval/15_datasets_html.py`
  -> `datasets/overview.html` (0.5 MB, self-contained; 11 tables, 16 tasks). Per table: site map by split, years,
  radius, split, CRS, notes, README and figure links; per task the class / species counts or regression target
  histograms, from `load_task`. Rerun after any dataset change. Observations: every task row has an `als_site_id`
  (100% lidar matched by construction), SatBird years are all 2022 (reference year), LFRDB has 350 rows outside CONUS.

### 2026-12-01 (Mac laptop)

- **BBS switched from route-years to one row per route** (user request; an agent had reported the task as per site-year).
  `data_cleaning/bbs/01_route_table.py` pools survey years (stop-1 occurrence in any year) -> `datasets/BBS_eval/bbs_eval.parquet`
  (2,788 routes, 1,386 train / 1,402 test, 444 species; 24 hybrid / form taxa dropped). `year` = rounded mean survey year;
  `year_mean`, `first_year`, `last_year`, `n_years`, `collection_year_AWS`, `year_diff_AWS(_max)` kept separately. Registry `bbs`
  and `tasks.py::_bbs` updated (`occ__<species>`); `route_presence.py` and `BBS_route_presence.parquet` removed.
- Features: ForPT / lidR / location need nothing new (cookie / coordinate keyed). AEF: 464 points at the new mean-year keys
  (COG route, `01_extract_aef.py`, 10 min, then stored as `part_bbs_occurrence_route.parquet`); NAIP: all 2,788 route discs at 150 m
  re-fetched (3,032 files, 23 GB streamed, 10 min; 22 points in no NAIP cell). Both on the Mac in `~/EAGLE_features`.
- Light probes (with and without `--with-location`) for all 5 feature sets, `--tasks bbs_occurrence` only, spliced into the existing
  result files (the other 14 tasks untouched; the probe overwrites a summary with only the tasks it ran): AEF 0.897, NAIP 0.838,
  ForPT 0.698, lidR+terrain 0.762, lidR 0.718, location 0.857 (mean AUROC, 346 species). Gains beyond location: AEF +0.039,
  NAIP +0.029, ForPT -0.005 (n.s.), lidR+terrain +0.011, lidR +0.012. Old route-year light numbers were AEF 0.899, location 0.858:
  the task is easier to read, not much different in score.
- Not rerun: the full (CV) probes for BBS, SatCLIP L10/L40 (no light run exists), Delta features directory (copy the new
  `alphaearth/part_bbs_occurrence_route.parquet` and `naip_clay/bbs_occurrence.parquet` there to probe on Delta).

### 2026-11-30 (NCSA Delta)

- **OFO in the light gain table explained** (user question): 23 test plots in 7 bootstrap cells, so replicates with
  2-3 distinct cells have a tiny target variance and R2 explodes (intervals -22..+2.6); and at l2 = 1e-2 location
  alone overfits (R2 -0.38/-0.45), so the gains are measured against a broken baseline. User: tune OFO's l2 and use
  it in the light probe. Added `14_tune_light_l2.py` (train rows only; writes `light_l2.yaml`), `probes.light_l2`
  (used by `02 --light` and `06 --light` unless `--l2` is given) and `light_retune_delta.sbatch`. Tuning started in
  the GPU job, which ended after AEF (best l2 1) and NAIP (10); full tuning + light reruns: job 24806293.
  Not done: fixing the bootstrap R2 denominator (proposed, not asked for).

- **Light gain beyond location** (user request; interactive GPU job 24805434, A100, 16 CPUs): `--light` and
  `--with-location` now combine (`probes.evaluate_gain(l2=...)`). All 5 feature sets x 15 tasks, 2-3 min per feature set
  (env `envs/litept-gpu`; logs `$WORK/benchmarking/logs/light_loc_<model>_i.log`). Fix found on the first try: with a
  fixed l2 the 1/sqrt(d) block weights are not absorbed by CV and multiply each block's penalty by its width (64x for
  AEF, 192x for location), so "both" scored below "features alone" (nlcd 0.509 vs 0.591). For a fixed l2 the weights are
  now rescaled by sqrt(D/2) (total variance = number of columns, half per block): nlcd both 0.544, gain +0.356. The
  full (CV) probe is unchanged. Results table above.
- **results.html: "Gain over location" mode** (user request): toggle next to the Light / Full selector; per task and
  feature set the gain with its 95% interval (shaded green / red, left bar when the interval excludes zero, hover for
  the three scores); a click shows an interval plot (gain over location, and what location adds beyond the features)
  and a table of location / features / both, P(gain <= 0), rows and test cells. Reads `<model>+loc/gains.csv` in each
  view (Full view: AEF, NAIP, ForPT so far). Checked by rendering the page in jsdom (gain and scores modes, expanded task).

- **SatBird summer registered; cookie and feature jobs submitted** (user: benchmark only, not an in-training eval task).
  `datasets/registry.yaml` `satbird_summer` (radius 300 m like winter; this also adds its 108k hotspots to the
  pre-training exclusion, `squares.EVAL_SITES`), task `satbird_summer_occupancy` (train + test, 92,421 hotspots, 614
  species), `03_lidar_sites.py` priority last. `validate_datasets.py satbird_summer`: 108,298 rows, test share 0.153.
  Site table rebuilt (old copy `als_cache/sites_before_satbird_summer_20261130.parquet`): 149,279 unique sites
  (satbird_summer 107,863, 48,227 shared between tables); 63,203 to fetch = 62,568 SatBird summer + 635 BLM AIM sites
  of the 2026-11-28 rebuild that had never been fetched. New sbatch wrappers `lidar_cache_delta.sbatch` (32 CPUs, 64
  workers, 4 h, `--max-hours 3.7`; ~1.75 h expected at 10 cookies/s) and `naip_clay_delta.sbatch`. Jobs: cache
  24805576; NAIP 24805578 (`--tasks satbird_summer_occupancy`, radius 300 m); ForPT 24805579 (`-p gpuA100x4 -t 12:00:00
  --radius-m task`, ~8 GPU-h at the r100 rate of 2.25 cookies/s; also does the new blm_aim r22.9 cookies) and lidR
  24805580 (task radii), both `afterany` on the cache. Balances before: CPU 18,081 / 20,000 h, GPU 941 / 1,000 h.
  AEF: the user authenticated Earth Engine on Delta (login node; `~/.config/earthengine/credentials`), then
  `01_extract_aef_ee.py --project eagle-lidar --tasks satbird_summer_occupancy` in the interactive job: 36,257 new
  points in 72 s (the rest were shared with winter), 0 with no valid pixel; all 92,185 unique (lat, lon, year) points
  of the task have a row (92,127 keys: 58 points coincide at 6 decimals).
- **SatBird USA summer ingested** (user request). `00_build_hf_season.py` repackaged the 2026-11-29 Drive extract
  into the HF layout (same columns, order and dtypes as USA_winter; 122,593 hotspots, 85,553 / 18,511 / 18,529;
  the 50,781 hotspots shared with winter have the same split) and uploaded it to `sammlapp/SatBird-labels` (commit
  9e670b6; README counts 2056fd3). `01_download.py` re-fetched both seasons from HF (winter hashes unchanged; winter
  raw is now on Delta too). Stage 2: 108,298 hotspots kept (13,895 no footprint with a year, 400 only products
  outside 2010-2023), 1,360 products, 107,863 unique `als_site_id`. Stage 3: `datasets/SATBIRD_USA_summer_eval/`
  (614 of 670 species published, 540 with >= 20 in train and test; test 15%). Not registered yet.
- **VegBench README** written (`datasets/VegBench_eval/README.md`); raw-file provenance is still not recorded.
- **One features directory** (user request: copy one dir, pass one argument). All derived features moved (`mv`,
  same filesystem) to `$WORK/benchmarking/features/` (1.6 GB, ~230 files; repo symlink `datasets/raw/features`):
  `alphaearth/` (was `aef/points_ee`), `naip_clay/<task>.parquet` (was `naip_clay/pooled`), `forpt/r<R>_z/` (was
  `embeddings/forpt`), `lidr_stdmetrics/r<R>/`, `satclip/*.ckpt` (was `satclip_weights`). Working files (cookies, NAIP
  partials and index, AEF COG index, ForPT weights) stay where they were. `src/eagle_bench/feature_sets.py` maps model
  name -> path, pooling and excluded columns; probe with `02_linear_probe.py --features <name> [--features-dir DIR]`
  (or `$EAGLE_FEATURES`), SatCLIP with `08_satclip_probe.py --model satclip_l10`. Producers (`01_extract_aef_ee`, `04`,
  `05`, `09` with new `--pooled-out`) write there by default. Smoke test on ofo_trees + nlcd (light) for all five
  sets: nlcd scores identical to the committed light results. How to copy and run elsewhere:
  `scripts/baseline_eval/README.md`, "Feature storage".
- **Data audit** (user request). `scripts/validate_datasets.py`: all 10 registry tables load, warnings only
  (unverified CRS: lfrdb, snapshot_usa, satbird_winter, bbs, butterflies; test share far from 0.5: vegbench 0.32,
  satbird_winter 0.13, ofo_trees 0.21, all from published / unit splits; bbs has no `year_diff_AWS`).
  - *SatBird USA summer*: downloaded 2026-11-29 18:08-19:44 UTC by `$WORK/datasets_raw/satbird/fetch_summer.sh`
    (Google Drive tarball streamed, images / environmental skipped; sha256 of the stream saved). tar exited 2 on
    "trailing garbage", but the extract looks complete: 122,593 hotspots = 122,593 target JSONs = 85,553 train +
    18,529 valid + 18,511 test. **Not ingested**: no `hotspots.parquet` (the format `01_download.py` expects from HF,
    which has no summer), no download_log / SOURCE.md, the fetch script is not in the repo, no eval table, registry
    entry, cookies or features. Also, the SatBird winter raw files are not on Delta: `datasets/raw/satbird` points to
    a dir that holds only `USA_summer`.
  - *BBS* (`bbs_to_parquet.ipynb`, `match_bbs_als_and_split.ipynb`): raw CSVs came from the user's OneDrive (no
    source, version or date recorded; `Routes.csv`, `SpeciesList.csv` not in the repo). The notebooks don't run as
    they are (relative paths assume another folder; cell 10 uses an undefined `test_routes`), and they write
    `BBS_train_test.parquet`; the registered `_als_available` table came from `scripts/litePT/check_lidar_sources.py`.
    Labels are stop-1 counts only. Matching uses the product nearest 2026, then keeps surveys within 3 years of it,
    instead of `match_3dep` per survey year. **Since 2026-12-01** the task is one row per route (`data_cleaning/bbs/01_route_table.py`
    -> `datasets/BBS_eval/`, README there): 2,788 routes pooled over 12,934 route-years, 444 species, 24 hybrid / form
    columns dropped, `year` = rounded mean survey year, `collection_year_AWS` and `year_diff_AWS` kept separately. Before, the task
    used the 12,934 route-years (each cookie 4.6 times). Split = `unit_split` by route (not spatial blocks); 1 pair of routes sharing
    a cookie straddles train/test (FL_Peninsular_FDEM_Desoto_2018).
  - *Butterflies* (`subset_and_split_butterfly.ipynb`): raw `butterfly-data-paper-slim` is not on Delta. The paths
    are mixed (`../` and `../../`) and the notebook writes CSVs; the registered parquet also comes from
    `check_lidar_sources.py`. `EAGLE_site_index` comes from `arange` over a polars `unique()` with no fixed order, so
    rebuilding could renumber sites. 265 sites have 282 `als_site_id`s (surveys in different years matched different
    products); the task keeps the first id per site and pools labels across them. Split = `spatial_split` on sites.
  - Minor: `datasets/VegBench_eval/` has no README (it is in `data_cleaning/vegbench/README.md`); `datasets/OFO_trees/`
    is the old 1-file dir.
- **lidR feature shards compacted** (next step 3): `13_compact_shards.py` merged each
  `features/lidr_stdmetrics/r<R>` into one file (r15 90 files -> 875 rows, r22.9 4,458 -> 8,888, r30 612 -> 6,061,
  r50 2,426 -> 24,171, r100 25,240 -> 51,533; site ids unique, read-back identical; row counts match the status table).
  Old shards in `$WORK/benchmarking/trash/lidr_stdmetrics_r*_shards_20261130`. Loading r100 went from ~15 min to < 1 s.
  `05_lidr_metrics.py` now buffers batch results and writes parts of ~5,000 rows (`--part-rows`); tested on 7 r15
  cookies in a scratch dir (parts of 4 and 3 rows with `--part-rows 3`).
- **Interactive results page** (user request): `scripts/baseline_eval/results/results.html`, built by
  `12_results_html.py` (also run by `07_unified_summary.py`). One 2.5 MB file, no external resources: light / full
  views, class-set toggle (full), model toggles, one row per task (blm_aim / ofo_trees group R² underneath); a click
  expands the per-target table (sortable, target filter, min n_test, metric selector, mean / median / q10-q90 footer).
  The full view's blm_aim / ofo_trees mix old and new targets until the full probes are rerun.
  Each expanded task also has a distribution chart (per-target dots, IQR box + median, mean diamond; one panel per
  target group; follows the metric / filters; hover for target names).

- Docstrings and comments (user request): every function in `src/eagle_bench`, `src/eagle_als` (incl. `coreg`) and
  `scripts/` (baseline_eval, litePT, naip, 3dep) now has a docstring, and calls into other modules carry a comment on what
  they return. No behaviour change (checked: ASTs identical apart from docstrings, except one split line in
  `04_embed_forpt.py`). The `naip_clay.py` module docstring named two functions that do not exist; fixed. Rule added to AGENTS.md.
- lidR light probes with blm_aim r22.9 (24782604/05) finished 03:26; results committed by the user (afe3162). No rerun
  needed. Filled the blm_aim lidR cells (mean r2 over the 8 targets: lidR 0.114, +terrain 0.210). Also in afe3162: `forpt+loc` is
  partial (13 classification/occurrence tasks, no blm_aim / ofo_trees; the 24782442 rerun was cancelled 2026-11-29).

### 2026-11-29 (NCSA Delta)

- **Light probes done in interactive job 24782747** (1 h, 8 CPUs): AEF, NAIP, ForPT (all tasks, ~2-5 min each),
  location RFF (new `06_location_baseline.py --light`), lidR with/without terrain (all but blm_aim; ~25 min each, almost
  all of it reading the 25,240 r100 shards). Per-target report `11_per_target_report.py` -> `per_target.md` (user
  request). Results section updated. Batch copies 24782601-03 ran anyway (same results); lidR r22.9 24782437 done, 24782604/05 pending.

- `--light` probe added (user decision above): `eagle_bench.probes.evaluate(l2=...)` does one `linear_probe.fit`
  instead of `fit_select`; `07_unified_summary.py --light` writes `results/light/summary.md`. Full probes queued
  earlier (24782438-42) cancelled by the user; light probes submitted as 8-CPU / 1 h batch jobs (interactive jobs are
  hard to get): alphaearth_center 24782601, naip_clay 24782602, forpt 24782603, lidr_std_terrain 24782604 and
  lidr_std 24782605 (both after lidR r22.9 24782437).

- Job check (evening): alphaearth_center+loc and naip_clay+loc done and committed; forpt+loc failed at blm_aim (no ForPT
  r22.9 dir; partial csv left uncommitted); lidR r22.9 timed out (submitted with -t 00:30:00), so its 4 dependent probes
  could never start (DependencyNeverSatisfied) and were cancelled. Resubmitted: ForPT r22.9 24782376, lidR 24782437,
  lidR probes 24782438-41, forpt+loc 24782442. User asked why probes are slow (expected seconds per task). Cost per --with-location run: ~28 task x
  class-set scenarios x 3 probes x (3 folds x 8 l2 + refit) = ~2,100 full-batch L-BFGS fits (up to 500 iterations,
  tol 1e-6), and the tasks are larger than a few hundred rows: satbird 34k train x 1.2k features x 587 species, bbs
  6.4k x 353, vegbench 6.2k x 73 classes. Not profiled yet (needs a compute node); options in the reply of this date.

- Old OFO table `datasets/OFO_trees/plots_w_als.*` deleted by the user; OFO source recorded (Zenodo 22731179, 2026-09-14).

- OFO rebuilt with one 30 m disc per plot (user decision): `data_cleaning/ofo/01_build_plots.py`, `02_export.py`,
  `targets.yaml` -> `datasets/OFO_trees_eval/` (109 plots, train 86 / test 23; 22 test plots per target). Filters:
  287 -> 279 stem-mapped -> 142 disc fits -> 134 3DEP -> 116 gap <= 3 -> 109 with a target (WADNR2023 has no live/dead).
  Fixes: PIRA (Monterey pine) was matched to the FIA "bayrumtree"; tanoak and other non-FIA codes classed by hand;
  3 DBH and 3 height errors. Registry `exclude_path` (new, `eagle_als.registry.eval_sites`) keeps all 287 plots out of
  pre-training. Check run (not kept): AEF centre mean R2 0.389 (basal_area 0.46, size_density 0.25, height 0.52);
  lidR r30 0.359 (0.27, 0.32, top height 0.81).

- **Jobs resubmitted smaller** (11:40): the first set (32-180 GB) sat for 4 h with reason None; free memory, not CPUs,
  is the bottleneck on the CPU partition (mixed nodes have 5-23 GB free). Now lidR 16 cores / 16 GB / 30 min; lidR and
  AEF probes 8 cores / 8 GB / 2-3 h; NAIP and ForPT 16 cores / 16 GB / 6 h. Still pending (None) after 10 min.
- **Gain beyond location implemented** (user request): `--with-location` in `02_linear_probe.py` fits location alone
  (the same 192 RFF features as `location_rff`), the features alone and both, on the rows that have the features;
  the concatenation scales each block by 1/sqrt(width) after standardization (equivalent to an l2 of l2 x width per
  block; reasoning in the script's docstring); 95% intervals from a paired cluster bootstrap over 0.25-degree test
  cells (500 replicates, probes not refitted). `eagle_als.linear_probe` got an optional `col_weight` (default off,
  so the pre-training probes are unchanged). Checked on synthetic data: bootstrap metrics with unit weights equal
  sklearn's; a 0.5 column weight at l2 = 1 equals l2 = 4. SatCLIP is not run with location (it is itself a function
  of location). Jobs: see next steps 1 / 1b. Also fixed: the lidR sbatch had lost its `#SBATCH` lines in the
  header rewrite earlier today.
- **lidR stdmetrics complete** at the task radii: job 24526193 finished 2026-11-25 14:08 (r100: 50,215 cookies in
  1 h 20 min, 11 cookies/s, 64 workers x batch 2), no failed batches. Rows: r15 875, r30 6,061, r50 24,171, r100
  51,533 (the same r15/r30/r100 cookies as ForPT). Every task has a row for each cached cookie except blm_aim (r22.9,
  not run).
- **Unintended run 24730284 (2026-11-28, ~30 CPU-h):** the sbatch was submitted without arguments, and the script's
  default was then a fixed 50 m disc for every site, so it wrote 50 m metrics for 57,553 sites of the 15/30/100 m tasks
  into `r50/` (shards `part_02426`-`part_08224`). They were moved to `$WORK/benchmarking/trash/lidr_r50_fixed50_job24730284`
  (deleting was blocked for the agent; the user can `rm -r` it). Checked: none of those sites is in a 50 m table.
  `r50/` still has ~8,900 rows of BLM AIM sites from when its radius was 50 m; the probe does not read them.
- **`scripts/baseline_eval/README.md` rewritten:** benchmark design, task table with links to each dataset's README,
  one description per baseline feature set, the run table, results; the Bridges-2 hand-off, the receiving-agent
  checks and other completed or stale sections removed. Butterflies has no dataset README yet (BBS: `datasets/BBS_eval/README.md`).
- **To stop this recurring:** `--radius-m` now defaults to `task` in `05_lidr_metrics.py` and `04_embed_forpt.py`;
  `lidr_metrics_delta.sbatch` has the full-run settings as defaults (`--radius-m task --workers 64 --batch 2`) and its
  header says where completion is reported; `scripts/baseline_eval/README.md` has a table of each step's normal command,
  output and "finished when" check.

### 2026-11-29 (NCSA Delta)

- Proposal: OFO features on the whole plot footprint (section above); waiting for the user's decision.

### 2026-11-28 (NCSA Delta)

- User's OFO target list: live, snag, conifer and hardwood basal area; mean tree size (QMD); large-tree density
  (DBH > 75 cm); top height; live tree density. Disc packing (non-overlapping discs fully inside the plot polygon,
  1 m tolerance, centre disc first; scratchpad `ofo_pack.py`), lidar-matched stem-mapped plots with DBH:
  r25 113 plots / 189 discs (test 24 / 31), r30 108 plots / 152 discs (test 24 / 30). Eshom2020, Cambria2021 and
  NEON2023 (0.04-0.08 ha) fit no disc; VP2022/TNC2023 (0.29 ha, 30.4 m radius) give one each; STEF2018 8 plots give
  53 (r25) / 30 (r30). Top height: 96 plots / 113 discs at r30 (no heights in Cambria, WADNR, STEF, CRBLDG, MNPK, SJGEO).

- OFO raw GeoPackages copied by the user to `datasets/raw/OFO_trees` (v5: 287 plots, 64,295 trees; plot polygons, tree
  points). Trees are stem-mapped in 278 of 287 plots (>= 90% unique coordinates); OHDS2024 is not (~29% unique).
  A 50 m disc at the plot centre is >= 95% inside the plot polygon for 41 of 287 plots, 24 of the 197 lidar-matched ones,
  of which 7 are FOCAL2020 (no DBH): 17 matched plots usable for DBH metrics at 50 m. Most plots are 0.04-0.3 ha
  (11-31 m radius), so 50 m does not fit them.

- **BLM AIM ingestion rebuilt** as numbered scripts (`data_cleaning/blm_aim/01_download.py` ... `04_export.py`, README
  with terms and decisions). Raw geodatabase re-downloaded from the BLM hub to `$WORK/datasets_raw/blm_aim`
  (symlink `datasets/raw/blm_aim`): it now has 24,024 visits incl. 2025; the 9,233 old rows are identical (values,
  coordinates, product, als_site_id, split). New table `datasets/BLM_AIM_eval/blm_aim_eval.parquet` (9,911 rows, 4,962
  train / 4,949 test, 5,046 PSUs), registry gets id `PrimaryKey`, radius 22.9, `targets` CSV. `tasks.py` lost the
  BLM special cases (target list, on-the-fly `als_site_id`); regression tasks take targets (and optional groups) from
  the registry; `probes`, `02_linear_probe.py` and `07_unified_summary.py` report per-group mean R2 and per-target R2.
  The old `datasets/BLM_AIM/BLM_AIM_plots.gpkg` is removed. Feature extraction and probes for blm_aim not rerun yet.

- Reviewed the OFO trees ingestion (`data_cleaning/ofo/create_ofo_eval_task.ipynb`, `datasets/OFO_trees/plots_w_als.parquet`);
  problems listed under Known data issues, target options in the open question. No data changed.

### 2026-11-25 (NCSA Delta)

- **lidR terrain fix:** `terra::terrain` errors on very small DTMs (`too few values for writing: 16 < 64`) and the error
  was outside the `tryCatch`, killing the batch and with it the whole run. Now any terrain error gives NA terrain
  columns, and `05_lidr_metrics.py` logs and skips a failed batch instead of aborting (retried on the next run). The
  remaining 58 r30 cookies, including the failing batch, ran on the interactive node. Two more bugs found on the way:
  batches whose cookies all had empty discs wrote 0-column parquet files that broke the resume scan (resubmission
  24522566 died in 31 s; now no file is written), and the next shard index was the file count, which after an
  interrupted run (gaps) overwrote two existing r30 shards; their cookies were recomputed, now max index + 1. r30 has
  6,061 rows, the same cookies as ForPT r30. r50 + r100 running in Slurm 24522657.
- **ForPT probe done** (all 15 tasks, both class scenarios); results in the comparison table. It crashed at the end
  writing `summary.md` (`tabulate` is missing in `envs/litept-gpu`); the CSVs were complete, `summary.md` and the
  unified summary were written afterwards with `envs/eagle-bench`.
- **lidR r50 done** (24,255 cookies in ~6 min); **r100 OOM-killed** after 1,320 cookies (job 24522657, 92 workers x
  batches of 10 cookies of up to ~1M points in 180 GB). Resubmitted as 24526193 with `--workers 64 --batch 2`
  (~1.5-2 h expected).

### 2026-11-24 (NCSA Delta, status check)

- **Torch-probe reruns done** (2026-11-12, 07:45-08:37): AlphaEarth centre, location RFF, SatCLIP L10/L40; results
  table above (results files committed 2026-11-24). Logs `$WORK/benchmarking/logs/probe_*.log`.
- **ForPT embeddings done** at all task radii: job 23829140 (r15/30/50, 58 min, ~7.7 cookies/s) and 23829141 (r100,
  6.4 h, ~2.25 cookies/s). 131 cookies failed with an empty disc (`zero-size array`; 7 r15, 38 r30, 84 r50, 2 r100),
  as expected from the edge-site QC; they count as `n_no_embedding`.
- **lidR job 23829139 failed** after 2 min (it waited ~a day in the queue, ran 2026-11-13 13:35): r15 done, r30 stopped
  on `[terrain] too few values for writing` in `lidr_metrics.R`; one failed batch kills the whole run.

### 2026-11-12 (NCSA Delta)

- **ForPT and lidR full runs submitted at the task radii (capped at 100 m).** lidR on 100 m discs costs ~7 core-s per
  cookie vs ~1.2 at 50 m (smoke test of 40 cookies per radius), so ~125 core-h in all: one 96-core job, 3 h limit.
  ForPT on two A100s: r15/30/50 (~32k cookies, 4 h limit) and r100 (~54k cookies, 16 h limit); at most 20 GPU-h.

- **Torch-probe reruns** of AlphaEarth centre, location RFF and SatCLIP L10/L40 started (AEF points copied from
  CyVerse by the user; SatCLIP in its own pixi env `envs/satclip`, checkpoints in `$WORK/benchmarking/satclip_weights`).
- **Speed tests:** ForPT on one A100 ~5.5 cookies/s, GPU busy ~47% (CPU preprocessing limits it) -> ~4-5 GPU-h for
  82k cookies. lidR stdmetrics ~1.4 s/cookie in R single-threaded; batches in parallel (`05_lidr_metrics.py
  --workers 28`) give 14 cookies/s, ~1.6 h for all cookies.
- **Cookie coverage QC** (`10_cookie_qc.py`), see Known data issues. Found because 9 of the first 1,500 ForPT cookies
  had no point in the disc (points only 87-100 m to the north of the site).
- **Clay NAIP fetch and probe**, all tasks: 32,593 files (253 GB streamed, nothing stored) in 14 min at ~40 files/s,
  0 failed; probe 40 min on 32 CPUs (torch). NLCD 0.606 vs 0.631 with the old sklearn probe and 0.636 in the Mac trial.
- **Lidar eval cache done** in `$WORK/benchmarking/als_cache`: 86,150 sites -> 82,160 cookies, 3,892 empty, 98 too
  few points, 0 errors (the 46 sites rejected for a 3-4 km elevation range were noise; all fetched after the filter
  fix). ~11 cookies/s with 64 workers on 32 CPUs (1.1/s on CyVerse), ~650 GB.
- **PDAL thread oversubscription:** `readers.ept` sizes its thread pool from the node's 128 hardware threads (load 517,
  rate 11 -> 7 cookies/s). `EAGLE_PDAL_THREADS` (set to 4 by `run_lidar_cache.sh`) fixes it.

### 2026-11-11

- Clay NAIP chosen; code written and validated (radius 0 = containing chip; 40 random points at 100/250 m: coverage
  1.00). NLCD-only trial on the Mac: bal. acc. 0.636 (AlphaEarth 0.751). Download from the Mac was network-capped
  (~1.3 files/s), so the full run moved to a cluster.

### 2026-11-10

- AlphaEarth centre pixel extracted through Earth Engine for all tasks (~7 min for 95k points; the COG route would read
  ~1 TB) and probed with the old sklearn probe. Re-extracted after SatBird changed to the USA winter task.
- ForPT embedder written and smoke-tested; lidR stdmetrics pipeline trialled on 20 cookies (56 stdmetrics + 7 terrain
  columns; heights < 0 clamped to 0).
- Lidar cache started on CyVerse (~1.1 cookies/s); moved to Delta on 2026-11-12.

## Why does AlphaEarth classify so well? (diagnostics plan, 2026-11-10, not run)

Two hypotheses: (H1) the embedding mostly encodes geographic position / regional context; (H2) label information leaked
in through AEF's training data (secondary summaries of the AEF paper list GBIF species records and geotagged Wikipedia
as text sources, alongside Sentinel-1/2, Landsat, GEDI, DEM, ERA5-Land, GRACE; to confirm in arXiv 2507.22291).

Tests for H1 (geography):
1. *Location-only baselines* on the same splits (location RFF and SatCLIP, now being rerun). AEF minus location-only =
   what AEF adds beyond position.
2. *AEF + location* vs location: incremental gain; and AEF residualized on location features.
3. *Displacement test* (cheap with Earth Engine): use AEF from points moved 30 m, 100 m, 500 m, 2 km, 10 km in a random
   direction at test time (train on true positions). Scores that survive 2-10 km displacement are regional context,
   not the site itself; the decay curve shows the spatial scale each task is really using.
4. *Within-region discrimination*: score only among test sites within the same ~50 km block (or pairs of nearby sites
   with different labels). Geography cannot separate neighbours; site-level information can.
5. *How much position is in the embedding*: predict lat/lon from AEF on the spatial hold-out (R², error in km).

Tests for H2 (training-data leakage):
6. *Map-vs-truth test (NLCD)*: NLCD reference points carry a field/photo-interpreted reference class; the NLCD 2021 map
   class at the same pixel sometimes disagrees. On the disagreeing points, does AEF predict the map class or the
   reference class? Predicting the map's errors means it has learned a map product rather than the land cover.
7. *Bird tasks vs GBIF*: eBird (SatBird) and possibly BBS records flow into GBIF. Compare AEF's gain over location-only
   on bird occupancy with its gain on tasks whose labels are not in GBIF (BLM AIM, OFO, NPS VMI plots, SnapShot only
   partly). A much larger gain for GBIF-sourced labels is consistent with leakage (not proof).
8. *Year test*: AEF embeddings of the survey year vs other years (2017 vs 2024). Static geography gives the same score in
   every year; real land-cover signal should degrade where the site changed.

Proposed order: 1, 3, 5 (cheap, most informative), then 6, then 2, 4, 7, 8.
