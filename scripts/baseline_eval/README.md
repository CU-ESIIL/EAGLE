# Baseline benchmark: frozen features + linear probe

EAGLE is building a model that summarises airborne lidar (3D laser scans of vegetation and terrain) into a compact
numeric description, an *embedding*. To know whether it is useful, we need a reference point: how well do existing,
off-the-shelf descriptions of a location predict ecological field data? This folder measures that. Each existing
*feature set* (satellite and aerial-image embeddings, location-only encodings, standard lidar metrics, a published
lidar model) is turned into one vector per field location, and a simple linear model is trained on those vectors to
predict land cover, vegetation type, species presence or plot measurements. The EAGLE encoder will be scored the same
way and has to beat these baselines.

Reusable code is in [`src/eagle_bench/`](../../src/eagle_bench/README.md); the scripts here wire it together.
**Current progress, results and open questions: [`benchmarking_working_doc.md`](../../benchmarking_working_doc.md).**

## Terms used below

- **3DEP**: the USGS 3D Elevation Program, which provides public airborne lidar for most of the US, flown as separate
  collections (projects) in different years with different sensors and point densities (about 2-30 points/m²).
- **Cookie**: the lidar point cloud within 100 m of one field location, cut from the 3DEP collection closest in time.
- **Embedding**: a fixed-length vector produced by a pretrained neural network that summarises an input (image,
  location, point cloud). *Frozen* means the network is used as is, without retraining it for the task.
- **Linear probe**: a linear model (logistic or linear regression) trained on top of frozen features. If the probe
  scores well, the information is present in the features in an easily usable form.
- **Spatial hold-out**: train and test locations come from different areas, so a model cannot score well just by
  memorising nearby training points.
- **NVC / USNVC**: the US National Vegetation Classification, a hierarchy of vegetation types from broad to fine:
  formation (e.g. temperate forest), division, macrogroup, group (e.g. a regional forest type).

## Benchmark design

- **Tasks.** Each task is a table of field locations in the contiguous US with a label, and each location is
  matched to a 3DEP lidar collection made within 3 years of the field survey (rules in
  [`data_cleaning/DATASET_INGESTION.md`](../../data_cleaning/DATASET_INGESTION.md)). The tables are registered in
  [`datasets/registry.yaml`](../../datasets/registry.yaml) (paths, columns, split, analysis radius). EAGLE's
  pre-training never uses lidar within 500 m of these locations. There are 15 tasks from 10 datasets, of three kinds:
  - **classification** (one class per location: land cover or vegetation type), scored by *balanced accuracy* (the
    mean of the per-class accuracies, so rare classes count as much as common ones);
  - **species occurrence** (presence/absence of each of hundreds of species per location), scored by mean *AUROC*
    over species (0.5 = random ranking, 1 = perfect); also mean average precision;
  - **regression** (continuous plot measurements such as vegetation cover or tree basal area), scored by *R²* per
    measurement. BLM AIM is reported as a mean R² per group of related measurements, not one mean over all.
- **Splits.** Each dataset's stored train/test split; nothing is re-split here. Usually a spatial hold-out: whole
  0.25° blocks (about 25 km) go to test, half of the data (`eagle_als.splits`). VegBench and SatBird keep the split
  published with them; BLM AIM splits by its sampling unit. Validation splits, where they exist, are not used.
- **Rare classes** (`--min-counts`, default 20 and 1). A class or species is scored only if it has at least this many
  locations in both train and test: 20 gives the well-sampled classes, 1 gives all of them.
- **Area per location (radius).** Each table has an analysis radius (the plot radius for plot surveys, otherwise
  chosen per dataset; default 50 m). Features that describe an area (aerial imagery, lidar) are averaged over a disc of
  that radius around the location. Features of a single point (AlphaEarth centre pixel, location encodings) use the
  point. Lidar is capped at the cookie's 100 m, so for BBS (150 m) and SatBird (300 m) lidar covers a smaller area than
  the aerial imagery.
- **Probe.** The same probe for every feature set: `eagle_als.linear_probe`, a single torch `nn.Linear` on standardised
  features, fitted with full-batch L-BFGS. Loss: class-balanced softmax (classification), one sigmoid per species
  (occurrence), squared error (regression). The L2 penalty (1e2 to 1e-5) is chosen by 3-fold cross-validation on the
  training rows. EAGLE's pre-training evaluation uses the same probe. A gradient-boosting probe for the lidar metrics is
  planned.
- **Missing features.** Locations without a feature vector (no lidar cookie, empty lidar disc at the edge of a
  collection, cloud-masked pixel, outside NAIP coverage) are left out of both train and test for that feature set and
  counted in `n_no_embedding`. Feature sets are therefore scored on slightly different subsets; check `n_no_embedding`
  before reading much into small differences. Missing values inside a vector are filled with the training median.
- **Lidar input.** One cookie per location (`als_site_id`), read from 3DEP with noise points removed and height above
  ground added (`eagle_als.fetch`, `eagle_als.cache`). Coverage checks: `10_cookie_qc.py` and Known data issues in the
  working doc.

## Tasks

Train / test = locations with a label in each split (from the AlphaEarth probe; lidar-based features cover slightly
fewer). For classification, the class counts are all classes and, in brackets, those with at least 20 locations per
split. Radius: analysis radius, with the lidar radius in brackets where it is capped.

| task | what is predicted | source data (details) | train / test | classes or targets | radius (m) |
|---|---|---|---|---|---|
| `nlcd` | **land cover class** (e.g. deciduous forest, cropland, developed) | NLCD 2021 accuracy-assessment points: 30 m pixels labelled by trained analysts from high-resolution imagery, used to check the USGS National Land Cover Database map ([README](../../datasets/NLCD_eval/README.md)) | 443 / 449 | 15 (8) NLCD Level II classes; class-balanced subset | 15 |
| `lfrdb_ecosys` | **vegetation type**: ecological system (regional plant community type, NatureServe) | LANDFIRE Reference Database: vegetation field plots from agencies and partners, compiled and typed by the US LANDFIRE mapping program ([README](../../datasets/LFRDB_eval/README.md)) | 4,041 / 3,986 | 112 (22) | 50 |
| `lfrdb_nvc_group` | **vegetation type**: NVC group | same plots | 4,041 / 3,985 | 114 (27) | 50 |
| `nps_vmi_macrogroup` | **vegetation type**: NVC macrogroup | National Park Service Vegetation Mapping Inventory: field plots used to map vegetation in national parks ([README](../../datasets/NPS_VMI/README.md)) | 3,441 / 2,667 | 57 (24) | 30 |
| `nps_vmi_group` | **vegetation type**: NVC group (finer) | same plots | 3,441 / 2,667 | 96 (23) | 30 |
| `vegbench_formation` | **vegetation type**: NVC formation (broadest level) | VegBench: vegetation survey plots with NVC labels at four levels, released with a train/test split ([cleaning README](../../data_cleaning/vegbench/README.md)) | 6,163 / 3,277 | 16 (11) | 50 |
| `vegbench_division` | **vegetation type**: NVC division | same plots | 6,163 / 3,277 | 21 (16) | 50 |
| `vegbench_macrogroup` | **vegetation type**: NVC macrogroup | same plots | 6,163 / 3,277 | 38 (27) | 50 |
| `vegbench_group` | **vegetation type**: NVC group (finest level) | same plots | 6,163 / 3,277 | 73 (41) | 50 |
| `bbs_occurrence` | **breeding bird species occurrence** (species counted on the route in any survey year within 3 years of the lidar) | North American Breeding Bird Survey: annual standardised roadside bird counts along fixed routes, pooled to one row per route ([README](../../datasets/BBS_eval/README.md)) | 1,386 / 1,402 routes | 444 species | 150 (lidar 100) |
| `butterflies_occurrence` | **butterfly species occurrence** (any record at the site) | butterfly monitoring counts from many programs, compiled in a published data paper ([notebook](../../data_cleaning/butterflies/)) | 136 / 129 sites | 387 species | 50 |
| `snapshot_usa_occurrence` | **mammal species occupancy** (species detected by camera traps; mostly mammals) | SnapShot USA: a coordinated nationwide camera-trap survey of mammals ([README](../../datasets/SNAPSHOT_USA_eval/README.md)) | 1,595 / 1,814 locations | 159 species | 100 |
| `satbird_winter_occupancy` | **winter bird species occupancy** (reported in winter birding checklists) | SatBird: eBird citizen-science checklists pooled at birding hotspots, packaged as a benchmark ([README](../../datasets/SATBIRD_USA_winter_eval/README.md)) | 34,327 / 6,187 hotspots | 587 species | 300 (lidar 100) |
| `blm_aim` | **rangeland vegetation measurements**: plant cover and bare-ground gaps (%), vegetation heights (cm), plant species richness | Bureau of Land Management Assessment, Inventory and Monitoring: standardised rangeland field plots, Landscape Monitoring Framework design ([README](../../datasets/BLM_AIM_eval/README.md)) | 4,962 / 4,949 plots | 8 measurements in 3 groups (cover and gaps, height, richness) | 22.9 |
| `ofo_trees` | **forest structure**: tree basal area (m²/ha) and number of trees per plot | Open Forest Observatory: forest field plots with mapped trees ([notebook](../../data_cleaning/ofo/)) | 146 / 51 plots | 2 measurements | 30 |

Butterflies has no dataset README yet; its ingestion is in the linked notebook. VegBench is
documented in its cleaning README. The OFO measurements are under review (working doc, open questions).

## Baseline feature sets

| feature set | category | what it describes | dim | area | script | results |
|---|---|---|---|---|---|---|
| AlphaEarth Foundations | satellite-image embedding | the 10 m pixel at the location, from a year of satellite data | 64 | point | `01_extract_aef_ee.py` | `results/alphaearth_center/` |
| Location (RFF) | location only | where the point is, nothing else | 192 | point | `06_location_baseline.py` | `results/location_rff/` |
| SatCLIP L10 / L40 | location embedding | what satellite images typically look like around that position | 256 | point | `08_satclip_probe.py` | `results/satclip_l10/`, `satclip_l40/` |
| Clay v1.5 on NAIP | aerial-image embedding | 1 m aerial photos of the area | 1024 | disc | `09_fetch_naip_clay.py` | `results/naip_clay/` |
| ForPT | lidar embedding (pretrained point-cloud model) | 3D structure of the lidar points | 1008 | disc ≤ 100 m | `04_embed_forpt.py` | `results/forpt/` |
| lidR stdmetrics (+ terrain) | derived lidar metrics (hand-designed) | height distribution, canopy cover, returns, terrain | 41 + 8 | disc ≤ 100 m | `05_lidr_metrics.py` | not probed yet |

- **AlphaEarth Foundations (AEF)** (Google DeepMind, 2025) is a *satellite-image embedding*. Google computed, for every
  10 m pixel on Earth and each year from 2017, a 64-number summary of that pixel's year of observations from optical and
  radar satellites (Sentinel-1/2, Landsat), spaceborne lidar (GEDI), elevation, climate and geotagged text. We sample the
  pixel at each location through Google Earth Engine (project `eagle-lidar`), using the survey year clipped to
  2017-2025, so older surveys use 2017 (`frac_year_clipped` per task). It is the strongest baseline so far; how much of
  its score comes from geography alone is still open (diagnostics plan in the working doc). `01_extract_aef.py` reads
  the same embeddings from public files instead (about 1 TB for all tasks). It was used only to check the Earth
  Engine values on NLCD (cosine similarity median 1.000; `results/alphaearth/`).
- **Location, random Fourier features (RFF)** is a *location-only* control. The only input is latitude and longitude,
  encoded as wave patterns at scales from 10 to 3,000 km (32 random directions on the sphere per scale, `cos(w·xyz +
  b)`) so a linear model can learn smooth regional patterns. It shows how much of a task can be predicted from where a
  location is, under the same split. What another feature set scores above it is what that feature set adds beyond
  geography.
- **SatCLIP** (Klemmer et al. 2023, [microsoft/satclip](https://github.com/microsoft/satclip)) is a *learned location
  embedding*. A network maps latitude/longitude to 256 numbers and was trained so that the vector for a place matches
  the Sentinel-2 satellite images taken there. At use it needs only coordinates, no imagery, so it encodes what places
  at that position typically look like, not what is on the ground at the survey site. L10 and L40 are a coarse and a
  fine spatial resolution (spherical-harmonic degree). We use the official package and checkpoints.
- **Clay v1.5 on NAIP** is an *aerial-image embedding*. NAIP (National Agriculture Imagery Program) is public aerial
  photography of the contiguous US, 0.6-1 m resolution, colour and near-infrared, refreshed every 2-3 years. Clay is an
  open foundation model for Earth observation, trained on satellite and aerial imagery from several sensors (including
  Sentinel-2, Landsat and NAIP). The Clay project published Clay v1.5 embeddings of NAIP over the US, one 1024-number
  vector per image tile of 256 × 256 pixels (256 m at 1 m resolution, about 154 m at 60 cm). We average the tiles that
  overlap the disc, using the NAIP year nearest the survey (2010-2021). For discs smaller than about 150 m this is the
  one tile containing the location, which is not centred on it. Only the averaged vector per location is stored.
  Details: `src/eagle_bench/naip_clay.py`. (`results/naip_clay_nlcd/` is an earlier NLCD-only trial.)
- **ForPT** (Yue et al. 2026, arXiv:2609.24787, [prs-eth/ForPT](https://github.com/prs-eth/ForPT)) is a *lidar
  embedding* from a published point-cloud foundation model, the closest existing analogue of what EAGLE is building.
  It was pretrained without labels on dense forest lidar (airborne, drone and ground scans). We apply it frozen to each
  cookie as in its authors' linear-probe recipe: point coordinates only, 5 cm grid, features of all network stages
  concatenated and averaged over the points. 3DEP is much sparser (2-30 points/m²) and mostly not forest, so it is
  outside the data ForPT was trained on. Details: `src/eagle_bench/forpt.py`.
- **lidR stdmetrics (+ terrain)** are *derived lidar metrics*: the standard hand-designed summaries foresters and
  ecologists compute from a point cloud, from the R package lidR (Roussel et al. 2020, `lidR::stdmetrics`). They are
  computed on height above ground within the disc: maximum, mean and spread of heights, height percentiles (5th to 95th),
  share of points above 2 m and above the mean (a canopy-cover proxy), cumulative height profile, share of first to
  fifth returns, share of ground points. We add terrain from the ground points (elevation mean and range, slope, north-
  and east-facing aspect, ruggedness TRI, relative position TPI, from a 2 m terrain model) and the ground point count.
  Probed with and without the terrain columns. The stored files also hold 13 laser *intensity* metrics (`i*`) and the
  point count `n` / `area`; these depend on the sensor and flight more than on the vegetation, so the probe leaves them
  out (`--exclude`, below; decision 2026-11-29). Script: `lidr_metrics.R`, run in batches by `05_lidr_metrics.py`.

## Running (NCSA Delta)

`$W = /work/hdd/bjud/sammlapp/benchmarking` (large data, never in git). Run from the repo root with
`PYTHONPATH=src`; environments are pixi envs under `envs/` (CLAUDE.md). Every script is resumable: rerun the same
command and finished items are skipped. The sbatch wrappers carry the settings of the last full run, so **run them
without extra arguments for the normal job**. Extra arguments go to the Python script and override the defaults.
Each wrapper's log is `$W/logs/<job-name>-<jobid>.out` and ends with `[<name>_delta] <date> done` when the script
returned without error (check `sacct -j <jobid>` too). The header of each file has the details.

| step | command (normal run) | output | finished when |
|---|---|---|---|
| site table (one row per lidar location) | `python 03_lidar_sites.py --out $W/als_cache/sites.parquet` | `sites.parquet` | prints site counts |
| lidar cookie download | `BENCH=$W WORKERS=64 bash run_lidar_cache.sh --max-hours 7` (tmux) | `$W/als_cache/cookies` | manifest has no pending sites (`read_manifest(...).status.value_counts()`) |
| cookie coverage QC | `10_cookie_qc.py --cache $W/als_cache --workers 28` | `qc_r50.parquet` | prints flagged counts |
| AlphaEarth | `01_extract_aef_ee.py --project eagle-lidar` | `$F/alphaearth` | prints per-task counts; rerun extracts nothing |
| Clay NAIP | `09_fetch_naip_clay.py --out $W/naip_clay --workers 16` (working files) | `$F/naip_clay/<task>.parquet` | prints per-task coverage |
| ForPT | `sbatch -p gpuA100x4 -t 16:00:00 embed_forpt_delta.sbatch` (task radii by default) | `$F/forpt/r<R>_z` | log `forpt-embed-<job>.out` ends with `done` |
| lidR stdmetrics | `sbatch lidr_metrics_delta.sbatch` (task radii, 64 workers x batch 2) | `$F/lidr_stdmetrics/r<R>` | log `lidr-metrics-<job>.out` ends with `done`, no `batch ... failed` lines |
| merge small shards | `13_compact_shards.py <dirs> --trash $W/trash` (no job may use the dirs meanwhile) | one `part_00000.parquet` per dir | prints rows per dir; old shards in `$W/trash` |
| probe | `sbatch probe_delta.sbatch <args>` (all tasks of one feature set per job) | `results/<model>/summary.*` | log `eagle-probe-<job>.out` ends with `done`; `summary.md` lists all tasks |
| combined table | `07_unified_summary.py` (also run by every probe) | `results/summary.md`, `results/results.html` | |
| dataset overview page | `15_datasets_html.py` (rerun when a dataset or task changes) | `datasets/overview.html` | prints one line per task |

Probe one feature set by name (`02_linear_probe.py --features <name>`): `alphaearth_center`, `naip_clay`, `forpt`,
`lidr_std_terrain`, `lidr_std`. The name sets the results name, the input path under `$F`, the AEF pooling and the
excluded lidR columns (table in `src/eagle_bench/feature_sets.py`; lidR leaves out `^i|^n$|^area$`, and `lidr_std`
also `^terrain_|^n_ground$`). SatCLIP: `08_satclip_probe.py --model satclip_l10` (or `_l40`). Location:
`06_location_baseline.py`. The explicit `--points` / `--embeddings` / `--naip-clay` / `--exclude` flags remain for
experiments.

Add `--with-location` to any of these to measure what the features add beyond location: location alone, the
features alone and both are probed on the same rows, and `results/<model>+loc/gains.md` gives the gain with a
bootstrap interval (method and reasoning in the docstring of `02_linear_probe.py`). It combines with `--light`
(`results/light/<model>+loc/`; all three probes at the fixed l2, the two blocks rescaled so the concatenation has the
same total variance as unweighted features, because no CV is there to absorb the block weights).

`{radius}` is replaced by each task's lidar radius. `02_linear_probe.py` rewrites `results/<model>/summary.*` with
only the tasks it ran, so always run all tasks of a feature set together.

Radii: `04` and `05` default to `--radius-m task`. A numeric `--radius-m` computes that disc for every site into the
same `r<R>` dirs, so use it only for experiments and with a separate `--out`. After a registry radius changes, run
only the new radius with `--radii <R>`. Adding a dataset: site table, cookie download, then each feature script; all
of them skip what is already done.

## Feature storage and running probes on another machine

Every derived feature set lives in one features directory `$F` (on Delta `$W/features`, linked from the repo as
`datasets/raw/features`). The probe scripts read it from `--features-dir`, else `$EAGLE_FEATURES`, else
`datasets/raw/features`; the producers (`01_extract_aef_ee.py`, `04_`, `05_`, `09_`) write into it by default.

    $F/alphaearth/part_<task>_<n>.parquet     AlphaEarth points (64-d)                 45 MB
    $F/naip_clay/<task>.parquet               Clay NAIP, pooled per point (1024-d)      0.7 GB
    $F/forpt/r<R>_z/part_*.parquet            ForPT per lidar radius (1008-d)           0.6 GB
    $F/lidr_stdmetrics/r<R>/part_*.parquet    lidR stdmetrics + terrain per radius     <0.1 GB
    $F/satclip/satclip-vit16-l{10,40}.ckpt    SatCLIP weights (embedded on the fly)     0.2 GB

Working files stay outside it: cookies (`$W/als_cache`), NAIP partial sums and file index (`$W/naip_clay`), the AEF
COG index (`$W/aef`), ForPT weights. To probe elsewhere (e.g. a laptop): copy `$F` (1.6 GB, about 250 files) and
`git pull` (the eval tables and `registry.yaml` are in git), then

    rsync -a delta:/work/hdd/bjud/sammlapp/benchmarking/features/ ~/eagle_features/
    export EAGLE_FEATURES=~/eagle_features        # or pass --features-dir ~/eagle_features
    PYTHONPATH=src python scripts/baseline_eval/02_linear_probe.py --features forpt --light

Environment: the CPU stack (pandas, pyarrow, numpy, scipy, scikit-learn, torch, pyyaml, tabulate); SatCLIP also needs
the `satclip` package. Feature dirs must hold only `part_*.parquet` shards (lidR, ForPT): merge many small shards with
`13_compact_shards.py` before copying.

## Results

- Dataset overview: [`datasets/overview.html`](../../datasets/overview.html) (self-contained; open after `git pull`).
  One card per registry table: site map (train / test, one dot per split and 4 km cell, CONUS), survey years per split,
  radius, split rule, CRS, notes, README link and the dataset's figures; per task the class counts or species
  prevalence (sortable, filterable; counts of classes with >= 1 / 5 / 20 rows in both splits) or per-target
  histograms (regression). Computed with `eagle_bench.tasks.load_task`, so it shows what the probes see. Built by
  `15_datasets_html.py` (~30 s, CPU env).
- Interactive page: [`results/results.html`](results/results.html) (one self-contained file, works offline: open it
  in a browser after `git pull`). Light and full probe views, one row per task and one column per feature set; click a
  task to expand a distribution chart (one row per feature set: a dot per target, box = middle 50% with median,
  diamond = mean; one panel per target group) and its per-target results (sortable, filterable by target name and test support, per-target metric
  selectable). A "Gain over location" mode (when `<model>+loc/gains.csv` exist) shows per task the gain of location +
  features over location alone with its 95% interval; a click shows an interval plot and the location / features /
  both scores. Built by `12_results_html.py`, which `07_unified_summary.py` runs.
- Combined table: [`results/summary.md`](results/summary.md): one row per task and rare-class setting, one column per
  feature set and radius.
- Per feature set: `results/<model>/summary.md` (headline metrics, rows used, `n_no_embedding`), `summary.csv`, and
  `per_target.csv` (per class, species or measurement).
- The comparison, its interpretation and what is stale (e.g. `blm_aim` until its features are rerun at 22.9 m) are in
  the [working doc](../../benchmarking_working_doc.md).
