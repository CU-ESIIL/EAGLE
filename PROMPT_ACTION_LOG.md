# Prompt Action Log

## 2026-06-26

### Prompt

User asked: "This repo is behind on some of the standard updates we've been making to other template repos like it needs the agents.md file and the prompt log and the ESIIL branding. Can you do a comprehensive update of the postdoc oasis so that it matches the working group oasis in style and setup but still geared toward postdocs instead of working groups. CU-ESIIL/Working_group_OASIS"

### Files and folders inspected

- Local Postdoc_OASIS repository structure
- Working_group_OASIS reference repository
- `mkdocs.yml`
- `README.md`
- `.github/workflows/`
- `docs/`
- `docker/`

### Actions taken

- Added `AGENTS.md` with postdoc-specific agent guidance.
- Added this prompt action log.
- Updated MkDocs navigation, branding paths, Material theme settings, CSS, and ESIIL visual styling.
- Reworked the homepage around the same repository-plus-website model used by Working_group_OASIS, adapted for postdoctoral researchers.
- Added postdoc work-plan and "how this postdoc project works" pages.
- Added ESIIL and team resource pages, public-facing site guidance, cloud triangle guidance, cite/reuse guidance, and practical GitHub/storage instructions.
- Added semantic image slots, process gallery folders, generated include files, and image slot generation scripts.
- Added non-blocking site health checks and a local template integrity check.
- Moved the JupyterLab runtime folder from `docker/` to `containers/` and updated the Docker image workflow.
- Updated GitHub Pages automation to generate image references, generate the site health report, and build with strict MkDocs before deploying.
- Added local artifact ignores for `.DS_Store`, `site/`, virtual environments, Node modules, and test results.
- Removed tracked `.DS_Store` files from the template.

### Verification

- Ran `python3 scripts/generate_image_slots.py`.
- Ran `python3 scripts/site_health.py`; remaining warnings are expected template placeholders.
- Ran `python3 scripts/check_template.py`.
- Ran `/private/tmp/postdoc_oasis_mkdocs_venv/bin/mkdocs build --strict --clean`.
- Confirmed strict build succeeds after fixing legacy missing asset links in older resource pages.

### Open questions and follow-up

- Confirm whether this template should keep the older resource guides in the main navigation or leave them available under the broader resources folder only.

## 2026-10-05

### Prompt

Investigate why SSL data loading looked slow on the GPU node (12 s/sample/worker in benchmark job 47443176), how throughput scales with workers, and how to make cookie fetching and sampling faster.

### Actions taken

- Added `scripts/litePT/profile_dataloader.py`: per-transform CPU cost and DataLoader throughput vs. worker count.
- Profiled the pipeline and grouped-vs-single EPT fetches; no pipeline code was changed.

### Verification

- The 12 s figure was worker start-up (spawn + imports) amortized over only 16 samples. Steady state is ~0.33 s/sample/worker and scales linearly (7 workers: 18-21 samples/s on RM-shared).
- One PDAL pipeline per tile (multiple polygons) fetched the same points 1.4-2.7x faster than one pipeline per cookie.

### Open questions and follow-up

- Decide whether to adopt the loader optimizations (pre-thinned cookies with cached intensity rank, no deepcopy in the view generator, faster elastic distortion) and per-tile grouped fetching in `eagle_als.cache`.

## 2026-10-05 (streaming design, raster HAG)

### Prompt

Design single-node streaming of 3DEP data (500 m squares, rolling buffer on node-local NVMe) and implement a cheaper height-above-ground calculation.

### Actions taken

- Measured PDAL fetch cost vs. read size, scattered vs. contiguous reads, concurrent decode throughput, and /ocean write/read throughput; wrote the single-node streaming design into the working-notes doc (Preprocessing efficiency section).
- `src/eagle_als/fetch.py`: `height_above_ground` now defaults to `method="raster"` (1 m mean-ground grid, nearest-cell gap fill, bilinear lookup; new helper `ground_raster_z`). The previous IDW k-NN method stays available as `method="idw"`.

### Verification

- 60 cached cookies (24.7 M points): raster 0.19 vs IDW 2.08 core-s per M points; median |difference| 1 cm, 99th percentile 13 cm per cookie.
- Live fetch of 3 random pre-training locations: ground-point HAG median 1-2 cm.

### Open questions and follow-up

- No-ground-class fallback (0.1% of cookies) differs from IDW by up to ~1 m at the 99th percentile; acceptable for now.
- Build the producer and `StreamingChunkDataset` per the design.

## 2026-10-06 (streaming implementation plan)

### Prompt

Read the working notes and `src/eagle_als/`, and prepare to implement the single-node streaming design.

### Actions taken

- Reviewed `fetch.py`, `cache.py`, `data.py`, `transforms.py`, `train_ssl.py` and the SSL config against the design.
- Added an Implementation plan to the working-notes doc (files to add/change, shard format, five steps with tests). No code changed yet.

### Verification

- `sinfo`/`scontrol`: H100 nodes w001-w010 have 104 cores and 2 TB RAM; `/local` on the interactive node is 6.1 TB.

### Open questions and follow-up

- Check `$LOCAL` size on an H100 node in the first job; measure S3 concurrency limits with the producer.

## 2026-10-06 (streaming plan A vs B)

### Prompt

Document plan A (fetch inside DataLoader workers) as the chosen streaming plan with plan B (separate producer, being built by another agent) as the alternative; implement A in separate modules and profile A against B.

### Actions taken

- Working-notes doc: added "Streaming plan A (chosen)" and relabelled B's sections as the alternative.
- Added `src/eagle_als/stream_pool.py` (SquarePoolDataset, FetchHelper subprocess, RoundRobinBatches, build_pool_loader), reusing B's sampler, square fetch and cookie cutting from `eagle_als.stream`.
- Added `scripts/litePT/profile_stream_compare.py` and `scripts/litePT/slurm/stream_compare.sbatch`.

### Verification

- Job 47472580 (64 cores): A 86 samples/s and B 103 samples/s uncapped; both sustain 40 samples/s capped; distinct squares per batch 1.00 (A) vs 0.99 (B).
- Start-up (5.5-44 min) was dominated by cold imports and SquareSampler init on /ocean, before any fetch.

### Open questions and follow-up

- Job 47476010: capped reruns with a warm environment, window-only CPU, and A at 12 uses per square.
- The trainer is not switched to plan A yet (train_ssl.py belongs to the other agent's work).

## 2026-10-06 (adopt plan A, remove plan B, node-local staging)

### Prompt

Switch the training workflow to streaming plan A, remove the plan B code (it is in git history, commit 895bafe), update the planning document, and get ready for a full training run.

### Actions taken

- `src/eagle_als/stream.py` -> `squares.py` (git mv): kept the square sampler, shard format, cookie cutting and square fetch, plus the fetch-helper `serve` loop; removed the producer, eviction and shard listing. It no longer pulls in torch, so fetch helpers start fast.
- `src/eagle_als/stream_pool.py`: uses `squares.py`; `build_pool_loader` offsets the square sequence by the start step and uses `in_order=False`.
- Removed `StreamingChunkDataset` / `build_ssl_dataset` (data.py), `slurm/producer_sweep.sbatch`, `slurm/stream_compare.sbatch`, and the stream mode of `profile_dataloader.py`; `profile_stream_compare.py` -> `profile_pool.py` (pool only).
- `train_ssl.py` and config: `data_mode="pool"` is the default and builds the loader once per job; `"cache"` stays for the overfit test (overfit_test.sbatch now sets it).
- `scripts/litePT/env.sh`: `PROJ_NETWORK=OFF`. PROJ's network grid cache is one SQLite file in $HOME; fetch helpers waited on its lock over Lustre, which stalled data loading for up to an hour. Also `EAGLE_ENV_PREFIX` to use a staged environment copy.
- New `stage_local.sh` / `pack_for_local.sh`: extract the environment (one zstd archive, `pixi_envs/eagle-litept-gpu-env.tar.zst`) and evaluation cookies (`cache/sites.tar`) onto `$LOCAL` at job start.
- New `slurm/pretrain.sbatch`: full 8-H100 run (batch 128 = 8 GPUs x 8 x accum 2), stops cleanly 30 min before the time limit, resumable.
- Working-notes doc: plan A marked adopted, plan B sections removed (measurements and the square fetch check kept), node-local staging and the PROJ finding recorded.

### Verification

- Pool loader smoke test on 8 cores: first batch 15.7 s (was 40 s), clean shutdown.
- Staged environment from a different path: extraction 19 s, imports 7 s (torch, spconv, flash_attn, pdal), live square fetch OK.
- 1-GPU end-to-end smoke test: job 47479028.

### Open questions and follow-up

- /jet home is 97% full (831 MB free).

## 2026-10-06 (README project documentation)

### Prompt

Write higher-level project documentation in README.md: training design, how to monitor training, planned experiments.

### Actions taken

- README.md: filled the empty "Project description" and added "Pre-training design", "Running pre-training", "Monitoring training" (run names, TensorBoard, metrics to watch) and "Planned experiments". Website-template sections left unchanged.

## 2026-10-05 - USNVC full taxonomy

### Prompt

Convert the USNVC catalog so every row includes its higher-level designations (Biome through Alliance).

### Actions

- Added `data_cleaning/usnvc_full_taxonomy.py`, which fills down each level and clears deeper levels at each row. It checks the result against `parent elcode`.
- Output: `datasets/vegbank/USNVC_catalog_full_taxonomy.csv`.

## 2026-10-06 - VegBank class quiz notebook

### Prompt

Design a notebook that shows a few example ALS tiles for a chosen classification level (e.g. Subbiome), then quizzes the user on a fresh tile from one of the shown classes. Level and number of classes configurable (default 5).

### Actions

- Added `scripts/3dep/vegbank_class_quiz.ipynb`. Config cell sets `LEVEL`, `N_CLASSES`, `N_EXAMPLES`, `RADIUS`, etc. It streams tiles with `load_als_cookie` (cached in `~/.cache/eagle_als_quiz`), shows 3D plotly examples per class, then runs an ipywidgets quiz with score and answer reveal. Class names for Division and below come from `USNVC_catalog_full_taxonomy.csv`.
- Tested the loading and class-selection logic headlessly (plotly stubbed). The plotly and widget quiz cells have not been run.

## 2026-10-06 - Quiz notebook: remove terrain slope

### Prompt

Tiles in `vegbank_class_quiz.ipynb` look very tilted (e.g. 50 m relief on a 50 m radius tile); suspected a processing error.

### Actions

- Checked the point clouds: not a processing error. Class-2 ground points alone span up to ~36 m across a 100 m-wide tile on steep terrain. The notebook was plotting raw elevation.
- `vegbank_class_quiz.ipynb` now plots height above ground by default (`HEIGHT_MODE = 'above_ground'`), interpolated from ground points. `'elevation'` restores raw Z. Cache key bumped to `_v2` (old cached tiles are ignored).

## 2026-10-06 - Quiz notebook: color by intensity

### Prompt

Add an option to color by intensity.

### Actions

- `vegbank_class_quiz.ipynb`: new config `COLOR_BY = 'height' | 'intensity'`. Intensity is stored in the tile cache (key bumped to `_v3`) and clipped to the 2nd-98th percentile per tile, since scales differ between sensors; no colorbar is shown in that mode.

## 2026-10-06 - False-color blends of HAG, intensity, return type

### Prompt

Develop several false-color options that blend height above ground, return type (only / first / intermediate / last) and intensity, in a separate .py module.

### Actions

- Added `scripts/3dep/false_color.py` with `false_color(hag, intensity, return_type, mode)` and five variants: `hsv_return_hue`, `hsv_height_hue`, `rgb_channels`, `ternary`, `palette_shaded` (`MODES`, `DESCRIPTIONS`).
- `vegbank_class_quiz.ipynb`: `COLOR_BY` accepts any variant, tiles now cache `ReturnType` (cache key `_v4`), and a new "Color options" cell draws one tile in every option.
- Checked on real tiles by rendering side views with matplotlib; the plotly figures have not been run.

## 2026-10-07 - BLM AIM LMF dataset summary notebook

### Prompt

Look at `datasets/raw/BLM...`, make a python notebook that loads and summarizes the dataset and provide a high level description of contents.

### Actions

- Added `scripts/blm_aim/blm_aim_lmf_summary.ipynb`: lists the 20 geodatabase layers, loads `I_Indicators`, `I_Species`, `F_POINT`, `F_POINTCOORDINATES`, and samples `F_PINTERCEPT` / `F_SOILHORIZON`, with summary tables, plots, a join example and usage notes.
- All cells were executed as a script and ran without errors; the notebook is saved without outputs.

## 2026-10-07 - BLM AIM tile viewer with measured cover

### Prompt

Read `scripts/3dep/vegbank_class_quiz.ipynb`, then make a notebook that visualizes tiles from the matched BLM AIM plots (`datasets/BLM_AIM/BLM_AIM_plots.gpkg`, same AWS product-matching columns); each tile should report the cover % from the AIM plot.

### Actions

- Added `scripts/3dep/blm_aim_tile_viewer.ipynb`. Tile loading, caching (shared cache dir) and false-color rendering are copied from the quiz notebook, keyed on `PrimaryKey` and `Latitude_WGS84`/`Longitude_WGS84`.
- Shows one row of tiles per quantile bin of a chosen cover column (`SORT_BY`), titled with state, visit date and shrub / grass / forb / tree / bare-soil cover %, plus a table of all cover columns per row and a single-plot view (`KEY`).
- Filters: `SPLIT` (train/test), `STATE`, `MAX_YEAR_DIFF`. Lives in `scripts/3dep` because `dataset.py` loads the tile index by relative path.
- Ran all cells as a script on real tiles (figures built, not displayed in Jupyter); notebook saved without outputs.

## 2026-10-07 - Convert PLOTS v4 Access database to parquet

### Prompt

The NPS PLOTS database (`datasets/raw/PLOTS_v4_Distribute_64`) is for MS Access and I'm on a Mac; convert it to parquet file(s).

### Actions

- Installed `mdbtools` via Homebrew (not on conda-forge) and added `data_cleaning/plots_accdb_to_parquet.py`, which writes one typed parquet per table of `PLOTS_v4_BE.accdb` to `datasets/PLOTS_v4/` (27 files, 2.2 MB).
- Finding: the distributed back-end is an empty template. The data tables (`tPlots`, `tPlotEvents`, `tPlotEventSpecies`, `tSpecies`, `tPhotos`, ...) have 0 rows; only the `x*_lu` lookups are populated (e.g. `xPLANTS_lu` 34,626 rows, `xVegAssociation_lu` 5,863 NVC types). `PLOTS_v4-64.accdb` is only the front end (forms/queries), with no survey data.

## 2026-10-07 - Crawl and harmonize NPS Vegetation Mapping Inventory plot data

### Prompt

From https://www.nps.gov/im/vmi-products.htm, find each park's vegetation inventory data product (park page -> IRMA DataStore profile -> open-format data package CSVs), download them, harmonize the plot data, and compile dataset questions/concerns per park plus a summary table of which products were accessible.

### Actions

- Found that the park pages and IRMA profiles are JavaScript-rendered, so used the IRMA REST API (`irmaservices.nps.gov/datastore/v8/rest/Profile/<id>`). Added `data_cleaning/nps_vmi/01_catalog.py` (141 park pages -> 824 products -> 103 "Field data ... Open Format Data Package" packages; every HTTP access logged in `catalog/access_log.csv`: 2 park pages 404, 3 profile 500s).
- `02_download.py` fetched 3,746 CSVs (401 MB) into `datasets/raw/nps_vmi/` (gitignored); a transient DNS failure was recovered by rerun (script skips existing files).
- `03_profile.py` profiled all packages; `04_harmonize_v4.py` and `05_build_core.py` (with shared `coords.py`) build `datasets/NPS_VMI/vmi_core_events|species.parquet` for 91 packages in 3 schema families (PLOTS v3/v4, NCPN `tbl*`, NER `Plots`/`Plots-Species`): ~56k events (98.7% georeferenced), ~560k species records.
- Coordinate repairs, each flagged in `qa_flags`: wrong/missing UTM zone (resolved against the park bounding box from IRMA), swapped easting/northing (GUMO), swapped lat/lon with lost longitude sign (CHAT, HOBE, OCMU, BUFF).
- `06_status_and_concerns.py` writes `catalog/package_status.csv` (all parks, with access/harmonization status) and `DATASET_CONCERNS.md` (cross-cutting concerns + generated per-park notes). `datasets/NPS_VMI/README.md` documents outputs.
- Not done: 12 custom-schema packages (9 Alaska parks, BIHO, CIRO, SCPN/WUPA); plot size/shape and stratum heights are not harmonized in the core tables; taxonomy not reconciled.

## 2026-10-07 - NPS VMI: ingest NVC community assignments, ALS-matching columns

### Prompt

Ingest community assignments for any datasets where they are provided, and make the unified parquet easy to match to ALS: community name (or null), freeform community name, year, WGS84 lat/lon, location accuracy flag.

### Actions

- `05_build_core.py`: gathers each event's final classification (PLOTS `NVC_Elcode`/`Classified_Code`, NER `NVC.ELCODE`, NCPN `tblFinalAssociationNames*`/`tblFinalClassification`/`tbl_Final_Classification`/`tblVegetation`), AA field call (`Primary_Code`), and freeform provisional names; resolves codes (and association names, matched on scientific or common name) against the USNVC catalog and rolls up to division/macrogroup/group.
- Added v3 `tAA`/`tAAEvents` accuracy-assessment points (19.6k events, no species lists), which carry many of the community calls; APPA and NATR `tAAEvents` skipped (different shape).
- Core events now ~75.8k rows; 24.8k resolve to an NVC community (was 10.4k), 28.1k have `community_name`, 41k+ have a community or freeform name.
- Added `community_name`, `freeform_community_name`, `year`, `lat_wgs84`, `lon_wgs84`, `location_accuracy_flag` (first columns); renamed `lon`/`lat`. `coords.py` now treats UTM zones outside 1-60 as missing.
- Updated both READMEs and `DATASET_CONCERNS.md` (per-park label coverage and sources).
- Caveats: park-local, provisional (CEPP/CEPS) and retired CEGL codes do not resolve; AA field calls are lower confidence (`nvc_code_source = aa_field_call`).

## 2026-10-08 - NPS VMI plot geometry assessment

### Prompt

Assess whether raw NPS VMI plot data can give a geo-referenced area per plot (GeoPackage), else add area/shape columns to the unified parquet; then update the docs only.

### Actions

- Assessed whether raw VMI plot data can give a georeferenced footprint per plot. Result: no (area/shape on ~40% of events; point-vs-center/corner undocumented; rectangle azimuth ~5%), so the unified format stays a parquet with area/shape columns.
- Documented the existing `plot_shape`, `plot_area_m2`, `plot_equiv_radius_m`, `plot_area_basis`, `plot_dims_flag`, `plot_azimuth_deg`, `gps_error_m` columns in `datasets/NPS_VMI/README.md`, and corrected the plot-size concern in `DATASET_CONCERNS.md` and its generator `06_status_and_concerns.py`.

## 2026-10-08 - LFRDB habitat-type evaluation dataset (GPS plots matched to ALS)

### Prompt

Ingest the public LANDFIRE Reference Database into datasets/raw and document how and when it was obtained; filter for GPS-based coordinates with enough decimals; match to ALS product and year with the helper functions and keep records within +/-3 years; plot summaries of community types and structure variables; drop records missing the primary evaluation column; make a 50% test holdout; export a parquet like the BBS, butterfly and OFO examples; write a dataset README.

### Actions

- Explored the public LFRDB first: coordinates are not rounded in general (about 97% of plots have 5+ decimals), but the 6,266 plots from sources flagged "YES, plot locations excluded" have 3 or fewer decimals while 95% of them are flagged GPS, so `LocMeth = G` alone is not a sufficient filter. The data dictionary's "nearest 100 seconds" wording looks like a typo.
- Added `data_cleaning/lfrdb/` (`01_download.py` to `05_finalize_eval.py`, README, `catalog/`). Downloaded nine regional `.accdb` files (2.1 GB) to `datasets/raw/LFRDB/` (gitignored) on 2026-10-08, with a provenance log (URL, UTC time, Last-Modified, sha256) in `catalog/download_log.csv`.
- Filters (539,373 -> 6,742 plots): valid coordinates, GPS, 5+ decimals, `field visit` type (added beyond the request: drops aerial, helicopter, photo-interpreted and remote visits), visit year, 3DEP coverage via `get_nearest_year_product`, collection year within +/-3 years (the big drop, since plots are mostly from about 2003), non-missing and non-`Unclassified` `ecosys` label.
- Wrote `datasets/LFRDB_eval/lfrdb_eval.parquet` (primary label `ecosys`; cover regression columns; ALS columns; `test_split` by 1-degree blocks, 50.1% test), `ecosys_split_counts.csv`, six figures and `README.md`.
- Caveats noted in the README: only 18 of 222 classes have 20+ plots in both splits; heights are almost always null; plot size is unknown; no point-cloud streaming check was run; 68% of rows are NPS plots.

## 2026-10-08 - NLCD land-cover evaluation task for lidar representations

### Prompt

Develop a simple evaluation task for lidar representations using NLCD classes as the target, preferably from manually verified points rather than modeled NLCD; table of target, coordinate and matching ALS product, with the label year matching the ALS collection year. Follow-ups: match column names of other datasets, more classes the better plus a coarser level, CONUS, stream 3DEP only to check availability without saving anything, and keep only rows where the label year equals the 3DEP collection year (widen to +/- 1 year only if under 1k rows).

### Actions

- Used the NLCD 2021 accuracy-assessment reference points (3,245 CONUS 30 m pixels, analyst-interpreted, primary + alternate Level II labels for 2016, 2019, 2021 with imagery dates); raw files in `datasets/raw/NLCD_AA2021/` (gitignored).
- `scripts/nlcd_eval/01_build_table.py` matches each point to the nearest-year 3DEP product (`product_name_AWS`, `collection_year_AWS`, `year_diff_AWS`, `als_site_id`, `test_split` as in other datasets), keeps `year_diff_AWS == 0` (1,089 rows, 16 classes + Level I column), and flags a class-balanced subset (988 rows, max 100 per class, max 10 per product).
- `scripts/nlcd_eval/02_check_streaming.py` streamed a 50 m crop for 1,006 rows including every balanced row (nothing cached): 956 ok, 49 empty, 1 transient S3 error; resumable, appends results (an uncaught PDAL error killed the first version before it saved).
- Wrote `datasets/NLCD_eval/` (parquet, status csv, README). Caveats: only 3,245 reference points exist so most classes have under 100; perennial ice/snow has 1 point.

## 2026-10-06 (eagle_als package README)

### Actions taken

- Added `src/eagle_als/README.md`: module map, per-module purpose and entry points, cookie / shard / sample formats, conventions (coordinates, HAG, crash isolation, evaluation-site exclusion, PROJ offline), and how to add transforms or datasets.
- `cache.py` docstring now points to that README (it referenced a non-existent `scripts/litePT/README.md`).

## 2026-10-06 (pretrain smoke test)

### Verification

- Job 47479028 (1 H100 on w004, 12 CPUs): staging to /local worked (environment 16 s, evaluation cookies 207 s); 220 steps of batch 128 (8 x accum 16) at ~13 s/step, data_frac ~0.06; clean timed stop with checkpoint; 1,184 squares fetched (69 empty, 2 errors), retired after a median 24 cookies.
- Exported RUN_NAME/BATCH did not reach the job, so it ran as ssl_s_pool_v1; its output was moved to runs/ssl_s_pool_smoke_47479028. `pretrain.sbatch` now reads run_name= and batch_size= from its arguments; README updated.

## 2026-10-06 (learning-rate warmup)

### Actions taken

- `configs/ssl_litept_s.py`: `warmup_steps = 2_500` (linear from 0 over the first 5% of 50k steps, then constant 1e-3). Previously there was no learning-rate warmup. The overfit test with a 100-step warmup (job 47450794) reached loss 7.59 vs 7.80 without (job 47450403).
- README: noted the schedule.

## 2026-10-06 (TensorBoard in VS Code)

### Actions taken

- Root `pixi.toml`: `tensorboard` and `torch-tb-profiler` (conda-forge) for VS Code's TensorBoard integration; removed a duplicate PyPI entry for `torch-tb-profiler`.

### Verification

- VS Code's own probe (`pixi run ... get_output_via_markers.py`) returns tensorboard 2.21.0 and torch_tb_profiler 0.4.3, which meet its requirements (>= 2.4.1, >= 0.2.0); TensorBoard served the smoke-test run's scalars from this environment.
- Root cause of VS Code's "TensorBoard is required" prompt: pixi printed a warning on stderr about its repodata cache being on a network filesystem ($HOME), and VS Code treated it as a failed probe. Added `~/.pixi/config.toml` with `[cache] repodata = "/tmp/pixi-cache-sammlapp/repodata"`; VS Code's probe now has empty stderr.

## 2026-10-07 (pre-training on any number of GPUs)

### Actions taken

- The 8-H100 job was waiting in the GPU queue (Priority), so pre-training now adapts to the GPUs and CPUs a job gets, for 1-2 GPU runs on GPU-shared.
- `configs/ssl_litept_s.py`: `grad_accum = "auto"`, `num_workers = "auto"`, new `max_batch_per_gpu = 8`.
- `train_utils.resolve_batching` (called from `train_ssl.py`): keeps the global `batch_size`; grad_accum = fewest micro-batches with at most 8 samples per GPU (8 GPUs: 2, 2 GPUs: 8, 1 GPU: 16); workers per GPU = (cores per GPU - 1) // 2 in pool mode (6 on a full node, as before). Explicit values still override. Clear error when batch_size does not split over the GPUs.
- `slurm/pretrain.sbatch`: no longer computes grad_accum; usage lines for 2 GPUs (`--cpus-per-task=26`) and 1 GPU (13 CPUs per GPU). README updated.

### Verification

- Resolver checked with the config for 8 / 2 / 1 GPUs (104 / 26 / 13 cores), 1 GPU with batch_size=16, an explicit grad_accum, cache mode with explicit num_workers, and 3 GPUs (error). `bash -n` on the sbatch. Not yet run on GPUs.

## 2026-10-08 (reading the ssl_s_2gpu curves; probe evaluation during training)

### Prompt

User asked how to interpret the TensorBoard curves of `ssl_s_2gpu` (loss flat after ~2k steps, `mem_gb` stepping up every hour or two), whether to lower the mask ratio and size, and to prepare a periodic classification probe on a fixed labeled eval set.

### Findings (ssl_s_2gpu, 2 H100s, steps 0-3780; last checkpoint step 3000)

- `loss` = `target_entropy` + `mask_kl`. The drop from 8.1 to 6.7 is almost all `target_entropy` (7.67 to 6.4); `mask_kl` stays at 0.25-0.33 and drifts down slowly (0.31 at steps 1500-2500, 0.26 at 3000-3800).
- The small loss rise at steps 1750-2500 matches the rise in `target_entropy` from the teacher-temperature ramp (0.04 to 0.07). `mask_kl` did not rise when the mask ramp ended, and `unmask_loss` (local views, never masked) flattened at the same time, so harder masking is not what flattened the loss.
- `mem_gb` was `max_memory_allocated()` since the job started, so it can only step up (on rare large batches, up to ~510k points against a ~310k median). It has been flat at 51.3 GB since step 2300. Not a leak.
- The run predates the Sinkhorn memory bank (no `sinkhorn_cookies` in its config).

### Actions taken

- New `scripts/litePT/TENSORBOARD.md`: how to read every logged metric. `train_ssl.py` writes it to each run's TensorBoard Text tab; also added to `ssl_s_2gpu/tb` as a separate event file.
- README "What to watch" table revised (flat loss is expected; judge runs on probes) and linked to the guide; new "Probe evaluation during training" paragraph.
- `train_ssl.py`: `mem_gb` is now the peak since the previous log line, plus new `mem_max_gb` (peak since the job started).
- New `src/eagle_als/probe.py`: fixed labeled cookie sets (table + cookie cache), one deterministic view per cookie prepared at startup, mean-pooled up-cast teacher features, logistic regression + cosine kNN (balanced accuracy, macro F1; train/test split column or 5-fold CV).
- `train_ssl.py`: with `eval_sets` in the config, rank 0 runs the probes every `eval_every` steps (default 1000) and at step 0 of a fresh run; the other ranks wait at a barrier. Logged as `eval/<set>/*`. Config keys `eval_sets = []`, `eval_every`, `eval_knn_k`.
- `check_embeddings.py` now imports `eval_transform` from `eagle_als.probe`.

### Verification

- 1-GPU smoke job 48795262 (cache mode, 40 steps, a 24-cookie dummy set with 3 cyclic labels): probes ran at steps 0, 20 and 40 (34 s at step 0 including CUDA warm-up, under 1 s after); `eval/*` scalars, `mem_gb` / `mem_max_gb` and the `guide` text appear in TensorBoard; training continued in train mode. Test run and label file deleted afterwards.
- On the command line, `eval_sets` needs dict literals (`{'name': ...}`), not `dict(...)`.

## 2026-10-08 (NLCD land cover as an in-training validation task)

### Prompt

User asked to add the NLCD_eval classification task as a periodic in-training check of the frozen feature extractor (linear probe and kNN, macro and per-class F1 in TensorBoard), in a way that makes it easy to add more evaluation tasks; then asked to score existing checkpoints on it.

### Actions taken

- New `src/eagle_als/evaluation.py`: task registry (`EvalTask`, `@register`), `build_tasks` from the config list `eval_tasks`, `run_tasks` (eval mode, no gradients, train mode restored), `tb_tag` (headline metrics `eval/<task>/*`, detail metrics such as per-class F1 in `eval_<task>/*`).
- `src/eagle_als/probe.py`: `ProbeSet` / `run_probes` replaced by the registered `classification` task `ClassificationProbe`: relative table paths from the repo root, `query` row filter, boolean or train/test `split_col`, `probes` choice, per-class F1 (`<probe>_f1/<class>`); macro F1 averages the classes present in the test rows.
- Config: `eval_sets` renamed `eval_tasks`; default task `nlcd` (label `nlcd_class`, `query="balanced_subset"`, `split_col="test_split"`), cookie cache chosen by `_cache_dir` (node-local copy if staged).
- Cookie cache `$EAGLE_SCRATCH/cache/nlcd` built for all 1,089 rows (1,035 ok, 51 empty, 3 too few points; 7.0 GB) and packed as `cache/nlcd.tar`; `slurm/pretrain.sbatch` stages it (`stage_local.sh sites nlcd`).
- `squares.EVAL_SITES` now includes the NLCD table (excluded sites 3,229 -> 4,318). Runs started before this change may have seen NLCD sites.
- New `scripts/litePT/eval_checkpoints.py`: scores a run's saved checkpoints (and a random init) on the eval tasks, writes `<run>/eval_checkpoints.csv` and optionally TensorBoard.
- README, `TENSORBOARD.md`, `src/eagle_als/README.md` updated.

### Verification

- Task build on a CPU node: 942 of 988 balanced rows usable, 15 classes (perennial ice/snow dropped), 726 train / 216 test, 74 s and 3.3 GB on rank 0.
- 1-GPU smoke job 48873059 (pool mode, 40 steps, `eval_every=20`): NLCD cache staged in 18 s; evaluation at steps 0/20/40, 6-7 s each; training continued.
- Job 48939251 scored checkpoints (linear macro F1, test split): `ssl_s_2gpu` init 0.285, 1000 0.318, 2000 0.341, 3000 0.302; `ssl_s_1gpu_test` init 0.281, 500 0.245, 1000 0.244, 1500 0.253, 2000 0.238. kNN macro F1 stays at or below init (0.21) in both runs. Chance 0.067.
- GPU-shared rejects `--cpus-per-task=13` per GPU (maximum 12).
- Follow-up: user set `eval_every = 300` (was 1000), since one evaluation takes about 7 s; at batch 128 that is about every 40 min on 2 H100s.

## 2026-10-08 - Correct collection dates in the AWS 3DEP registry; start leaf-on field

### Prompt

Take collection dates and location from the AWS registry and infer leaf-on/off (provider statement preferred, else external phenology) as a boolean metadata field. Follow-up: find the robust way to get a collection date for every product, update the registry, and list the curated datasets that need matching re-run.

### Actions

- Found that `collect_start/end` were only populated for 1,033 / 2,278 products (exact-name WESM merge) and that `collection_year` was the publication year (`..._LAS_2019` names) for hundreds of products.
- Added `src/streaming/3dep/leaf_on/` steps 01 (normalized WESM match, 2,249 dated), 01b (measured GpsTime from the EPT root node, 1,830 usable), 01c (reconcile + write registry). WESM and measured dates agree for 99% (exact match) and 95% (normalized match) of products.
- Registry: `collect_start`, `collect_end`, `collection_year` updated (789 years changed); added `collection_year_prev`, `collect_dates_source`, `collect_dates_check`. Details and the list of curated datasets to rematch are in `datasets/USGS_3dep/leaf_on/README.md`.
- Leaf-on steps 02-04 (provider metadata scrape, MODIS NDVI phenology from Planetary Computer, merge) written; 02 done, 03 still running, 04 not yet applied.

## 2026-10-08 - Document the 3DEP registry

### Prompt

Document this in datasets/USGS_3dep/README.md.

### Actions

- Added `datasets/USGS_3dep/README.md`: registry files and columns, how collection dates are now obtained and checked, the list of curated datasets to re-match, and the in-progress leaf-on method with its limits.

## 2026-10-08 - NAIP <-> 3DEP coregistration research and lookup-database pipeline

### Prompt

Perform accurate spatial alignment between NAIP and USGS 3DEP; try approaches, design an evaluation in metres, report performance and caveats on flat cropland, closed forest and complex landscapes, implement a module; then: design a landmark-based held-out evaluation (not biased to urban areas) and prepare a cluster pipeline that builds a precomputed lat/lon lookup of NAIP/3DEP products and coregistration calibrations.

### Actions

- Added `src/eagle_als/coreg/` (data access, estimators, physical model with fitted sun/cast shadows and relief lean, large-area const/affine field model with spatial CV, evaluation helpers, landmark helpers, `pipeline.py`, `lookup.py`).
- Added `scripts/naip/01-10_*.py`, `scripts/naip/COREGISTRATION_NOTES.md` (running findings) and `scripts/naip/cluster/` (SLURM workflow, README with cost model).
- Key findings: plain matching is biased by cast shadows and relief lean; errors are smooth fields (constant in Iowa, ~1.5 m/km cross-track gradient in hilly PA); see the notes file. Landmark evaluation and the final report (`COREGISTRATION_REPORT.md`) are not finished; the working-document artifact has not been updated; nothing is committed.
- Environment: `leafmap` (added by the user) installed with `pixi install --locked`; leafmap pip-installed `overturemaps`.

## 2026-10-09 - Embedding (collapse) check as a validation task

### Prompt

Inspect run ssl_s_2gpu_2 (mask_kl rising, NLCD probes falling); run the embeddings check, add it as an eval step (do not increase keep_ckpts), and explain what it measures.

### Actions

- Added `src/eagle_als/embedding_check.py`: the collapse statistics from `check_embeddings.py` (cookie/point effective rank, cosine similarity, point std) as a registered `embedding_check` eval task; registered in `evaluation.TASK_MODULES`.
- `scripts/litePT/check_embeddings.py` now uses the shared module (same inputs and numbers); docstring notes `--cache` for runs whose cache was node-local.
- Config `ssl_litept_s.py`: added task `embed` (256 held-out NLCD cookies) to `eval_tasks`; TensorBoard `eval/embed/*`. Documented in README and `TENSORBOARD.md`.
- Ran `check_embeddings.py` on ssl_s_2gpu_2 (checkpoints 7000-9000 + random init) as slurm job 48979752; check_embeddings needs a GPU (spconv), it cannot run on CPU nodes.

## 2026-10-09 - SSL components documentation

### Prompt

Read the top-level README and `ssl.py`; describe each SSL component (Sinkhorn, losses, student-teacher, masking and matching, up_cast, network layers, spatial resolution through the network, how embeddings are made) in `src/eagle_als/README.md` under "SSL components", for a reader new to Sonata.

### Actions

- Added the "SSL components" section to `src/eagle_als/README.md` (before "Conventions"). Documentation only; no code changes.

## 2026-10-09 - NLCD land-cover quiz notebook

### Prompt

Write another quiz notebook based on the NLCD classification task.

### Actions

- Added `scripts/3dep/nlcd_class_quiz.ipynb`, adapted from `vegbank_class_quiz.ipynb` (same tile streaming, caching, coloring and widget quiz) for `datasets/NLCD_eval`: Level I or Level II classes, balanced/stable/all subsets, known-empty tiles skipped via the status csv, a red outline of the labeled 30 m pixel, strict and lenient (alternate-label) scores, and a confusion table of answers.

## 2026-10-09 - Leaf-on field added to the AWS 3DEP registry

### Prompt

Scheduled checks (every 20 min) until the leaf-on pipeline was complete.

### Actions

- NDVI sampling (`03_modis_ndvi_samples.py`) stalled repeatedly (laptop sleep, hanging COG reads); added read retries, GDAL/STAC timeouts, search retries and a per-year deadline. It was stopped with 2002-2022 sampled; 2023-2024 and some skipped reads are missing.
- Fixed a bug in `04_merge_leaf_on.py` (np.interp on unsorted day-of-year gave ~100% leaf-on everywhere; first run's registry was restored from a backup before the fixed run).
- Registry now has `leaf_on`, `leaf_on_source`, `leaf_on_frac`, `leaf_on_provider`, `leaf_on_note`. Validation against provider labels: 65.5% agreement (n=348, 328 off / 20 on). Provider statements are often templated requirements, so strong contradictions with the phenology (59 products) get `leaf_on` null and source `conflict_provider_vs_phenology`.
- 118 products have no leaf-on value (72 from 2023, 13 from 2024, 5 undated, 28 other). Documented in `datasets/USGS_3dep/README.md` and `leaf_on/README.md`.

## 2026-10-09 - Leaf-on label replaced by a collection-season rule

### Prompt

NDVI is a poor proxy for deciduous leaf state (conifers; Maine in December reads 0.6) and multi-month or shoulder-season collections cannot be binary. Replace the label: only June-September -> one value, only December-March -> the other, null otherwise; no imagery or NDVI.

### Actions

- The review notebook built earlier in the day (`05_leaf_on_review.ipynb`) was removed as obsolete; the small `ndvi_curve()` refactor in `04_merge_leaf_on.py` stays (behaviour unchanged).
- Added `src/streaming/3dep/leaf_on/05_leaf_on_from_dates.py`. Registry `leaf_on` is now True for June-September-only windows, False for December-March-only, null otherwise; `leaf_on_source` = `collection_season`. Result: 201 True, 541 False, 1,536 null.
- The request literally said June-September = False and December-March = True; this was taken as a slip and implemented as summer = leaf-on True (flip the two month sets in the script if it was intended).
- `leaf_on_frac`, `leaf_on_provider`, `leaf_on_note` kept for reference only. Both READMEs updated; the working-document artifact has not been updated.

## 2026-10-09 - Remove NDVI/provider leaf-on columns and scripts

### Prompt

Remove the old columns and scripts since they won't be used.

### Actions

- Dropped `leaf_on_frac`, `leaf_on_provider`, `leaf_on_note` from the AWS registry (`leaf_on`, `leaf_on_source` unchanged).
- Deleted `02_provider_leaf_text.py`, `03_modis_ndvi_samples.py`, `04_merge_leaf_on.py`. Left `leaf_on/provider_evidence.csv` and `leaf_on/modis_ndvi_samples.parquet` (now unused) pending a decision. Leaf-on sections of both READMEs rewritten.

## 2026-10-09 - sPlotOpen ingestion, filtering, ALS matching, split and attribute summary

### Prompt

Look at `datasets/raw/splot_open` and the BBS, butterfly and OFO ingestion/matching/split code; write ingestion + filtering + ALS matching + train/test split scripts for sPlotOpen (precise locations only, a flag for which plants were recorded, +/-3 years of ALS), and summarize the plot-level attributes (cover, CWM traits, structure) so benchmark targets can be chosen.

### Actions

- Added `data_cleaning/splot_open/` (`01_ingest.py`, `02_filter_and_match_als.py`, `03_split_and_export.py`, `04_summarize_targets.py`, `README.md`, `catalog/`), modelled on the LFRDB pipeline.
- Filters: US, valid coordinates, `Location_uncertainty <= 25` m, >= 4 decimals, 3DEP footprint, |year gap| <= 3. `Plant_recorded` is a flag (`plants_recorded_class`, `woody_only`), not a filter. Split: 50% by 0.1-degree lat/lon block (seed 20260909).
- Result: 19,098 US plots -> 10,906 located with a lidar footprint -> **82** within 3 years (81 CVS, 1 VegBank; 41 train, 41 test). The year rule removes almost everything (plots mostly 2001-2004, lidar mostly 2010+); gap <= 5 yr gives 203, <= 10 yr 892.
- Layer cover is null for all 82 matched plots (exists only for VegBank 2000-2004) and all height columns are null for the whole US portion; CWM traits are available for 80 of 82. Targets are not chosen yet.
- Wrote `datasets/SPLOT_eval/` (`splot_open_eval.parquet`, `attribute_summary.csv`, `attribute_availability_by_year_gap.csv`, figures, README). The CWM values appear to be natural-log transformed (inferred, not stated in the dataset notes).
- Raw-data derived parquet files are in the gitignored `datasets/raw/splot_open/derived/`. `01_ingest.py` reads the species and metadata files with `encoding_errors="replace"` (a few original species names are not UTF-8).

## 2026-10-09 - Snapshot USA occupancy / encounter-rate task

### Prompt

Skip sPlotOpen. Look at `datasets/raw/snapshotUSA_2019-2023` (sequences = annotated camera-trap records, deployments = camera locations/dates); targets are per-species encounter rate or occupancy per location. Write ingestion, filtering, ALS matching and split scripts.

### Actions

- Added `data_cleaning/snapshot_usa/` (`01_ingest_and_count.py`, `02_filter_and_match_als.py`, `03_split_and_export.py`, `README.md`, `catalog/`) and `datasets/SNAPSHOT_USA_eval/` (table, long species table, species summary, figures, README).
- Found that `Deployment_ID` is reused across years (46 IDs), so sequences are joined on (Year, Deployment_ID); with the ID alone 4,710 sequences fall outside their deployment dates.
- Filters: >= 4 coordinate decimals, >= 7 survey nights, 3DEP footprint, lidar within +/-3 yr. 9,679 deployments -> **4,761** (3,409 locations); 50% spatial split by 0.1-degree block (seed 20260909; no location in both splits).
- Targets: `occ__<species>` and `rate__<species>` (independent events, 30-min rule, per 100 camera-nights) for 45 eligible wild species with >= 20 present deployments in both splits; all 276 detected species in `species_events_long.parquet` and `species_summary.csv`.
- sPlotOpen was dropped by the user: `data_cleaning/splot_open/` and `datasets/SPLOT_eval/` are no longer in the working tree (not removed by this session); the earlier sPlotOpen log entry is kept as history.

## 2026-10-09 - Snapshot USA per-location occupancy and detection-rate tables

### Prompt

Create separate per-location targets for occupancy and detection rate, one row per location with a matched ALS product; require only 1 record in each of train and test to include a species.

### Actions

- Added `data_cleaning/snapshot_usa/04_location_targets.py`. Deployments are pooled by `location_id`; each location keeps the lidar product matched by most of its deployments (ties: smaller year gap) and only deployments on that product are pooled (22 of 4,761 left out, 12 locations).
- Wrote `datasets/SNAPSHOT_USA_eval/location_occupancy.parquet` and `location_detection_rate.parquet` (3,409 locations: 1,715 train, 1,694 test; 159 wild species present at >= 1 location in each split) and `location_species_summary.csv`. 73 of the 159 have fewer than 5 locations in one split. Updated both READMEs.

## 2026-10-09 - Snapshot USA "-20" per-location evaluation set

### Prompt

Create a separate eval set called "...-20" where the minimum number of occurrences of the species in either split is 20.

### Actions

- `04_location_targets.py` takes `--min-locations N` (default 1, output unchanged). N = 20 writes `datasets/SNAPSHOT_USA_eval-20/` (occupancy and detection-rate tables, species summary, README): same 3,409 locations and split, 39 wild species with >= 20 locations in both train and test (min 25 train / 23 test). Read "minimum in either split" as at least 20 in each split.

## 2026-10-09 - Snapshot USA data-prep README resynchronized

### Prompt

Update the data prep README; the user's and the session's versions had drifted apart.

### Actions

- `data_cleaning/snapshot_usa/README.md`: kept the user's Dryad link, replaced the now-contradictory "no provenance" sentence, restored the `--min-locations N` note on the stage 4 row (the user's copy lacked it), listed the outputs of stages 3 and 4 (including `SNAPSHOT_USA_eval-20/`), added the location-level rules and a location-table results table, and extended the intro.

## 2026-10-11 - NestWatch lidar cookie explorer notebook

### Prompt

Following the vegbank_class_quiz.ipynb example, build a notebook in data_cleaning/data_exploration that visualizes lidar cookies of 30 m radius centered on reported nests from the NestWatch dataset. Only select nests whose reported year is within +/- 1 year of a matching lidar tile (see get_nearest_year_product in get_als.py), and let the user select a species or list of species to filter nest observations to.

### Actions

- Added `data_cleaning/data_exploration/nestwatch_lidar_cookies.ipynb`. Config cell takes `SPECIES` (common names or codes), `N_SHOW`, `MAX_YEAR_DIFF` (default 1), `RADIUS` (default 30), and display options. It matches the selected species' nests with `get_nearest_year_product`, keeps those within the year limit (one per Location ID by default), streams cookies with `load_als_cookie`, and draws a shared-scale grid of 3D scenes plus a table of the shown nests with map links. It reuses the tile/plot helpers from `scripts/3dep/vegbank_class_quiz.ipynb`.
- The notebook treats a `ValueError` from `get_nearest_year_product` (all covering products have NaN `collection_year`) as "no match"; `get_als.py` is unchanged.
- Test run (Mountain Bluebird, 4 cookies): 24,829 attempts, 18,069 with ALS coverage, 3,515 within +/-1 year, 1,301 after one-per-location.

## 2026-10-11 - NestWatch cookie plots: height-dependent thinning

### Prompt

Does the visualization downsample points? If so, retain full point density above 3 m HAG and greatly reduce density below 3 m.

### Actions

- `nestwatch_lidar_cookies.ipynb`: replaced the uniform `MAX_POINTS` random thinning with `HIGH_HAG = 3` (all points at or above are plotted) and `LOW_KEEP_FRAC = 0.1` (fraction of points below that are kept). Falls back to Z when a cookie has no ground points.

## 2026-10-29 - Ingest VegBench and match to 3DEP lidar

### Prompt

Read the README and a couple of data_cleaning workflows, then ingest VegBench (curated train/val/test split of California vegetation surveys): check which surveys have lidar within N years (N = 0..5, usually 3) and add the 3DEP tile info to a table with coordinates, NVC labels at each level, survey year and plot id.

### Actions

- Added `data_cleaning/vegbench/01_match_als.py` (modelled on `snapshot_usa/02_filter_and_match_als.py` and `lfrdb/03_filter_and_match_als.py`), `README.md` and `catalog/` counts.
- Wrote `datasets/VegBench_eval/vegbench_eval.parquet` (10,455 surveys with year gap <= 3) and the gitignored `datasets/raw/vegbench/derived/vegbench_als_covered.parquet` (all 37,380 covered surveys).
- Counts for N = 0..5: 2,477 / 6,721 / 8,723 / 10,455 / 11,687 / 13,462. The VegBench split is kept as given; no new split was made.

## 2026-10-29 - VegBench label turnover and dataset ingestion guide

### Prompt

Using repeated-location VegBench surveys, characterize how labels at each taxonomy level turn over with time, in a repo script with outputs. Also write data_cleaning/DATASET_INGESTION.md: general steps to ingest a new dataset and the target output format for an evaluation-ready dataset.

### Actions

- Added `data_cleaning/vegbench/02_label_turnover.py`: finds revisit pairs (<= 5 m, >= 1 yr apart; 549 pairs, 306 sites), computes label agreement per level and gap bin with site-bootstrap intervals, and writes `catalog/turnover_*.csv`, `turnover_summary.txt` and `datasets/VegBench_eval/figures/01_label_turnover.png`. Summary added to `data_cleaning/vegbench/README.md`.
- Added `data_cleaning/DATASET_INGESTION.md` (steps, folder layout, eval table columns, checklist), written from the lfrdb, snapshot_usa, nps_vmi and vegbench pipelines and `eagle_als` (`cache.py`, `probe.py`, `squares.EVAL_SITES`).

## 2026-10-29 - VegBench class counts per level and split

### Prompt

Summarize / visualize the number of samples per classification level and split.

### Actions

- Added `data_cleaning/vegbench/03_class_counts.py`: rows per class, level and split for the eval table (and the full benchmark), a per-level summary (classes per split, classes only in test, classes with >= 20 rows), a rank-abundance figure and a stacked-bar figure for the six coarsest levels. Outputs in `data_cleaning/vegbench/catalog/` and `datasets/VegBench_eval/figures/02-03_*.png`; summary table added to `data_cleaning/vegbench/README.md`.

## 2026-10-29 - SatBird ingestion and task-variant guidance

### Prompt

Ingest SatBird (labels on Hugging Face lack coordinates; the full set is a 152 GB Drive archive). Do not rely on third-party datasets of unknown provenance for coordinates: get hotspots in bulk from the eBird API. Build 4 classification variants (all species or species with > 20 occupied sites in each of train and eval) x (encounter rate or binary occupancy), and update the ingestion guide to recommend the "all" and per-split minimum variants.

### Actions

- Found that the HF targets pickle (122,593 hotspots x 670 species) has no coordinates or species names; the Drive holds only one 154.7 GB tarball. The split CSVs of two companion HF datasets (`cisosdm/SatBirdxsPlotOpen`, `SatBirdxSatButterfly`) carry 2023 coordinates for 87,939 hotspots; they are used only as a cross-check to drop moved hotspots.
- Added `data_cleaning/satbird/` (01 download via eBird API `ref/hotspot/US-<state>`, 51 bulk calls; 02 filter and 3DEP match with year = 2022; 03 1-degree block split and four variants), `README.md`, `catalog/`.
- eBird returns coordinates for only 55,399 of the 122,593 ids (others were merged, hidden or are personal locations); 27,384 remain with lidar within 3 yr. Wrote `datasets/SATBIRD_eval/` (606 species) and `datasets/SATBIRD_eval-20/` (518 species), each with encounter-rate and occupancy parquet files, plus README and figures.
- Updated `data_cleaning/DATASET_INGESTION.md` with a "Recommended task variants" section ("all" and "-20", rate and presence tables) and a checklist item; added the table to `squares.EVAL_SITES`. Cookie cache not built.

## 2026-10-29 - SatBird: lidar match over the pooled label years

### Prompt

Pooled checklists make a single survey year wrong: match any lidar year within the pooled checklist range, with the latest year in the range as the preference, and document this clearly.

### Actions

- `satbird/02_filter_and_match_als.py` now lists every 3DEP product covering a hotspot (`lookup_3dep_by_latlon`) and accepts any collection year in 2010-2023; the latest year in the window is chosen. `year_diff_AWS` is the gap to the window (0 inside); `label_year_min`/`label_year_max` added. `03_split_and_export.py` keeps gap 0.
- Result: 48,048 hotspots (was 27,384 with a +/-3 yr rule around 2022), 1,320 products, collection years 2010-2023; 618 species ("all") and 537 ("-20"). Gap table N = 0..5: 48,048 / 48,126 / 48,136 / 48,184 / 48,254 / 48,254.
- Documented the rule and its consequences in `data_cleaning/satbird/README.md`, `datasets/SATBIRD_eval/README.md` and `DATASET_INGESTION.md` (step 5 note for pooled labels).

## 2026-10-29 - Baseline evaluation harness (AlphaEarth + linear probes) and Bridges-2 handoff

### Prompt

Evaluate lidar embedding models and alternative representations (AlphaEarth first) on the benchmark suite (BBS, BLM AIM, LFRDB, NPS VMI, butterflies, OFO trees, SnapShot USA, VegBench, NLCD) with linear probes, in scripts/baseline_eval with reusable code in src/. Then: document for a handoff to a local agent on Bridges-2; do not drop sites whose year has no AlphaEarth imagery (use the closest year); add SatBird (all and -20).

### Actions

- Added `src/eagle_bench/` (`tasks.py`: 16 task loaders on the stored spatial splits; `aef.py`: AlphaEarth COG reader from Source Cooperative with nearest-year fallback; `probes.py`: logistic / ridge linear probes) and its README.
- Added `scripts/baseline_eval/` (`01_extract_aef.py` resumable extraction, `02_linear_probe.py`, `extract_aef.sbatch`, `README.md` with the handoff steps and checks).
- Measured: 93,971 unique points need ~33,400 COG blocks (~1 TB read, ~100 MB kept); too heavy for a laptop, so the full extraction was not run. Tested the probes on random embeddings (chance-level scores) and the reader on 2 real points (unit norm, 81 valid pixels). No probe results yet.

## 2026-10-29 - Unify data cleaning: plan, NPS VMI gap, eval-site exclusion, one table per dataset

### Prompt

Review data_cleaning/* against DATASET_INGESTION.md and propose changes to unify cleaning and output formats. Then: set NPS VMI to year_diff <= 3, add eval sites to avoid pretraining leakage, publish only full class tables (no "-20" copies) and compare "all" vs ">= 20 samples" in the evaluation workflow; splits need not be stable except for datasets with a published split (VegBench keeps `split`/`test_type` and always gets bool `test_split`: True for both test types, False for train and val). SatBird is being reworked separately.

### Actions

- `data_cleaning/nps_vmi/07_filter_split.py`: `year_diff_AWS < 3` -> `<= 3`; reran: 4,293 -> 6,264 plots (gaps 0/1/2/3 = 1,149/693/2,451/1,971), still ~50% test, 151 groups / 82 macrogroups.
- `src/eagle_als/squares.py`: `EVAL_SITES` now also lists LFRDB, SnapShot USA, NPS VMI and VegBench (pretraining squares are redrawn if within 500 m of them; earlier scratch runs are not reproducible).
- `eagle_bench.probes.evaluate(..., min_count=)` and `02_linear_probe.py --min-counts` (default 20 and 1) give both class-set scenarios from one table; `tasks.py` loads `SNAPSHOT_USA_eval` and `SATBIRD_eval` only (`satbird_occupancy_20` removed). Checked on random embeddings: SnapShot 159/39 species, SatBird 618/537, NPS group 86/19 classes (all/>=20).
- `DATASET_INGESTION.md`: replaced "all/-20 variants" with the single-table rule, added the published-split rule. Not done yet: delete the `-20` folders, shared `match_3dep`/`spatial_split` helpers, column renames, registry, VegBench `test_split`, notebook-to-script conversions.

## 2026-10-29 - Shared ingestion helpers, dataset registry, CRS policy, stable splits

### Prompt

Splits must be stable once the ingestion protocol is final. Build the shared helpers and the registry. Also add coordinate reference system handling to the protocol: check the raw CRS rather than guess, and standardize the output CRS.

### Actions

- Added `src/eagle_als/crs.py` (`source_crs`, `to_wgs84` with no default CRS, `check_lonlat`, `candidate_crs`; output WGS84), `match.py` (`match_3dep`, `apply_year_gap`, `gap_counts`; checked against 150 stored LFRDB rows: identical product, years and site ids), `splits.py` (`spatial_split`: block hash + seed, so a row's side never depends on other rows; checked stable under dropping and shuffling rows; default 0.25 degree blocks because 1 degree gave 0.29-0.76 test shares on NPS/LFRDB) and `registry.py` with `datasets/registry.yaml` (10 tables, source CRS and verified/assumed status).
- `squares.EVAL_SITES` now comes from the registry. It also adds BLM AIM, which had never been excluded (reads GeoPackages via `sites.read_table`). `eagle_bench/tasks.py` takes paths and columns from the registry; all 15 tasks load frames identical to before the refactor (hash comparison); OFO now reads the GeoPackage.
- Added `scripts/validate_datasets.py` (warnings only). First run: NPS VMI, OFO and BLM have no `als_site_id`; BBS no `year_diff_AWS`; source CRS unverified for LFRDB, SnapShot, SatBird, BBS, butterflies. Fixed NPS (`als_site_id` added, rest of table unchanged).
- `DATASET_INGESTION.md`: CRS step, `match_3dep`, `spatial_split`, registry, frozen-split rule. Not done: migrating existing datasets to `spatial_split` (a one-time re-split, pending confirmation of the defaults), verifying the assumed CRSs, notebook datasets to scripts, column renames, VegBench `test_split`.

## 2026-10-29 - OFO: registry points at the current parquet; cookie id added

### Prompt

The OFO parquet lacked `total_trees` (the GeoPackage had it); fix how the parquet is made.

### Actions

- Not a dropped column: the notebook already writes `plots_w_als.parquet` with every column. The table without `total_trees` was the stale `plots_w_als_als_available.parquet` (Oct 6, written before the tree-size columns were added). The registry now points at `plots_w_als.parquet` (197 plots).
- `create_ofo_eval_task.ipynb` save cell now calls `add_site_ids` so both outputs carry `als_site_id`. Regenerated `plots_w_als.gpkg` and `.parquet` from the existing gpkg with the same call; ids equal the stale file's on all 194 shared plots. The stale `_als_available.parquet` and `_als_status.csv` are no longer used and can be deleted.

## 2026-10-29 - Re-split of the self-split datasets with the shared protocol (frozen from here)

### Prompt

Defaults confirmed (0.25 degree blocks, 50% test, seed 20261029). OFO keeps its provider flag `withhold_from_training`; butterflies move to spatial blocks; BBS (routes) and BLM AIM (primary sampling units) keep their design units as the splitting unit; NestWatch and VegBank deferred; SatBird left to the user.

### Actions

- `splits.unit_split(df, unit_col)`: whole units to test by a hash of (seed, unit id), so stable and never splits a unit. BBS: `RouteID` (2,923 routes; test 0.500). BLM AIM: `SegmentPolygonID` (4,767 units; 0.496). Applied to all three BBS tables (`BBS_train_test`, `_als_available`, `BBS_route_presence`) and `BLM_AIM_plots.gpkg`; no unit straddles the split.
- `splits.spatial_split` (0.25 degree blocks): LFRDB (0.497 test), SnapShot (0.519 deployments, 0.532 locations, no location in both; 40 deployment-level and 150/37 location-level species), NPS VMI (0.435, flagged by the 0.05 tolerance warning: parks cluster), NLCD (0.506, was 25%), butterflies (0.487 of 265 sites; 0.428 of rows, since sites differ in visits). Scripts `lfrdb/05`, `snapshot_usa/03`, `nps_vmi/07`, `nlcd/01` call the shared function (local copies and seeds removed) and were rerun; notebook split cells for BBS, BLM AIM and butterflies were rewritten but not rerun, the existing outputs were updated with the same calls. Butterfly CSV: only `test_split` changed.
- Dataset READMEs for LFRDB, SnapShot and NLCD updated with the new split numbers. Not yet updated: NPS VMI README numbers, BBS/BLM/butterflies docs (none exist), the stale `*_eval-20` folders (nothing reads them), VegBench `test_split` column.
- Old split files kept in the session scratchpad only; the tracked ones are recoverable from git.

## 2026-10-29 - NestWatch NAIP chips notebook

### Prompt

No nests could be spotted in the 3DEP lidar cookies (`nestwatch_lidar_cookies.ipynb`). Build a version that pulls NAIP imagery for visual inspection, using only nest observations with NAIP from the same year as the observation; reuse the NAIP access code in `scripts/naip`.

### Actions

- New `data_cleaning/data_exploration/nestwatch_naip_chips.ipynb`, same configuration/structure as the lidar notebook (species list, N_SHOW, one attempt per location, seed). Draws random nests (since 2010), keeps those where `eagle_als.coreg.data.search_naip(grid, years=[nest year])` finds a survey, reads the chip with `read_naip`, and plots RGB (or CIR) with a dashed 30 m circle matching the lidar cookie. Chips and "no coverage" results are cached in `~/.cache/eagle_naip_nestwatch`.
- Tested by running the code cells as a script (N_SHOW=4): 4 of 8 candidate nests had same-year NAIP; chips rendered.
- Note: "same year" uses the STAC `naip:year`; the acquisition date can fall in the following calendar year (e.g. nest 2021, NAIP flown 2022-04-28). The date is shown in each title.

## 2026-10-29 - VegBench test_split, stale folders removed, READMEs brought up to date

### Prompt

Do not worry about NPS 0.435 test; remove the stale `-20` folders; add VegBench `test_split`; update stale READMEs.

### Actions

- `vegbench/01_match_als.py` adds bool `test_split` (`split == "test"`: True for both test sets `acc` and `strat`, False for train and val); `split`/`test_type` kept. Reran: rows and every other column identical (10,455). Registry entry now uses `test_split`; the benchmark task still drops val.
- Deleted `datasets/SNAPSHOT_USA_eval-20/` and `datasets/SATBIRD_eval-20/` (git rm; recoverable from git history). `snapshot_usa/04_location_targets.py` lost its `--min-locations` option and writes only `SNAPSHOT_USA_eval/` (reran, outputs unchanged). Left for the SatBird rework (user): `data_cleaning/satbird/03_split_and_export.py` (`MIN_VARIANTS` still writes `SATBIRD_eval-20/`, which would recreate the folder), `data_cleaning/satbird/README.md` and `datasets/SATBIRD_eval/README.md`.
- READMEs: SnapShot (data and cleaning), LFRDB, NLCD (split description and counts), NPS VMI (documented `07_filter_split.py` and `vmi_classification_task.parquet`, which had no entry), baseline_eval (NPS 6,108 rows). Still missing per the protocol: `datasets/VegBench_eval/README.md`.

## 2026-11-10 - SatBird: ingest the original dataset's labels and split only (USA winter)

### Prompt

Remove the ingestion workflow that matched eBird hotspots from partial data; use only the original dataset's data, now in the HF repo `sammlapp/SatBird-labels` (USA_winter; summer not complete). Follow the original dataset's data split, do not invent one.

### Actions

- `data_cleaning/satbird/`: `01_download.py` now fetches the label files from the HF repo (`hf download`, or `--source` a local snapshot); the eBird API download, companion-split cross-check, "still a public hotspot" and "moved" filters, and the own 1-degree block split are gone (`03_split_and_export.py` replaced by `03_export.py`). `02_filter_and_match_als.py` only checks coordinates and matches 3DEP (pooled 2010-2023 rule unchanged). All scripts take a season argument (`USA_winter` default; `USA_summer` once released). Old catalog CSVs replaced by `*_USA_winter.csv`.
- USA winter: 53,361 hotspots, 48,008 with 3DEP, 47,688 with a product collected 2010-2023. Split is SatBird's: 34,327 train / 7,174 val / 6,187 test (`split`, plus bool `test_split`, val False; test share 13%, deliberate). 587 species published (scientific names as columns, `enc__` / `occ__`); 467 with >= 20 hotspots in each of train and test.
- Output `datasets/SATBIRD_USA_winter_eval/`; registry entry `satbird_winter`; task `satbird_occupancy` renamed `satbird_winter_occupancy` (train + test only). READMEs updated (satbird, dataset, baseline_eval, ingestion doc example).
- Removed the stale SatBird files: `datasets/SATBIRD_eval/` (old summer table, recoverable from git), the old raw eBird/pickle/companion-split files, and `view_satbird.ipynb`.
- Not done: summer run pending the HF upload; cookie cache not built.

## 2026-11-10 - AlphaEarth baseline via Earth Engine (centre pixel), all tasks

### Prompt

Check the status of the baseline-evaluation machinery and run the AlphaEarth baseline; cache data under the shared benchmarking folder; use the centre pixel only; use Earth Engine (project `eagle-lidar`) instead of downloading COG blocks.

### Actions

- Environment (CyVerse, 4-CPU cgroup quota): uv venv `/home/jovyan/envs/eagle-bench` (rasterio, pyproj, geopandas, scikit-learn, tabulate, earthengine-api). `datasets/raw/aef` is a symlink to `/home/jovyan/data-store/data/iplant/home/shared/esiil/als/benchmarking/aef`.
- COG route checked on NLCD (892 points, 7.5 min at ~2 blocks/s). The COGs are band-interleaved 1024x1024 zstd blocks (~0.5 MB per band), so one pixel's 64-d vector costs ~32 MB; the full suite is 33,464 blocks (~1.07 TB, est. 4.5-5 h), the same for centre or disc.
- New `src/eagle_bench/aef_ee.py` and `scripts/baseline_eval/01_extract_aef_ee.py`: centre-pixel sampling through Earth Engine (`GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`, year mosaic, `sampleRegions` at 10 m, nearest-year fallback), same shard format (c00..c63). All 95,410 points in ~7 min; none missing, none needed another year.
- Orientation check (open item in the baseline README) done: EE vs COG centre pixel cosine 1.000 median over 892 NLCD points (5th percentile 0.988); same year for all.
- Probes: `02_linear_probe.py --points datasets/raw/aef/points_ee --pooling center --model alphaearth_center --n-jobs 4`; results in `scripts/baseline_eval/results/alphaearth_center/`. Headlines (min_count=20): NLCD bal. acc. 0.751; VegBench formation 0.517, group 0.351; LFRDB ecosys 0.564; NPS VMI group 0.566; BBS AUROC 0.884; SatBird AUROC 0.932; SnapShot 0.803; butterflies 0.662; BLM AIM mean R2 0.511; OFO 0.266.
- Partial COG-route results (NLCD, disc and centre) are in `results/alphaearth/`.

## 2026-11-11 - Clay v1.5 NAIP embeddings ingestor

### Prompt

Build an ingestor for the Clay v1.5 NAIP embeddings on Source Cooperative and get them for the eval tasks; probe input is the embedding averaged over a disc around the coordinate, disc size per task (user to define). Follow-up: do not save the tiles, only the summarised embedding per eval point.

### Actions

- Listed the bucket (1.2 M files, 6.5 TB) and found that a point's file follows from lat/lon by USGS quarter-quad naming (no STAC search); verified on 10 files against the chip footprints. Chips are 256 m (1 m NAIP) or ~154 m (60 cm).
- New `src/eagle_bench/naip_clay.py`, `scripts/baseline_eval/09_fetch_naip_clay.py`, `--naip-clay` option in `02_linear_probe.py`. Each file is downloaded, pooled for the points that need it, and dropped; resume checkpoints are per-point weighted sums only.
- Checks: radius 0 equals the containing chip (max diff 0), 40-point run at 100/250 m has full coverage. Not run: the full fetch (30-45k files, 230-350 GB; ~1.3 files/s from the Mac, so intended for CyVerse) and the probes; radii come from `radius` in `datasets/registry.yaml` (user is filling it in; blank ones stop the run); runbook for another machine in CLAUDE.md.

## 2026-11-11 - Clay NAIP embeddings: NLCD-only trial

### Prompt

Resume the NLCD-only trial of evaluating NAIP embeddings.

### Actions

- Ran `09_fetch_naip_clay.py --tasks nlcd --out ~/naip_clay_nlcd` on the Mac (radius 15 m from the registry): 100-point dry run (0 points without a cell, coverage 1.00, year gap 0), then the full 892 points / 891 files. The laptop slept mid-run and 195 files failed with DNS errors; rerunning the same command retried only those (3.2 min). All 892 points have an embedding.
- Probe: `02_linear_probe.py --naip-clay ~/naip_clay_nlcd --model naip_clay_nlcd --tasks nlcd --n-jobs 4`: bal. acc. 0.636 (8 classes, min_count=20), 0.499 (15 classes); AlphaEarth centre pixel 0.751. Results in `scripts/baseline_eval/results/naip_clay_nlcd/`. The probe also rewrote the shared `results/summary.md` (adds the NLCD rows).
- Docs: working doc (NAIP section), CLAUDE.md status table and runbook step 2 (blank radius now falls back to `--default-radius`).
- Not done: full all-task run (intended for CyVerse); radii for tables still blank in the registry.

## 2026-11-12 - Lidar eval cookie cache on NCSA Delta

### Prompt

Review the repo guidance and benchmarking working doc, then launch the lidar cookie eval cache download to $WORK=/work/hdd/bjud/sammlapp/ on NCSA Delta (8 h, 32-CPU job).

### Actions

- pixi is not on Delta and the `curl | bash` installer was blocked for the agent; built a conda-forge env with python-pdal 3.5.5 at `$WORK/envs/eagle-bench` via the `miniforge3-python` module instead.
- Rebuilt the site table with `03_lidar_sites.py --out $WORK/benchmarking/als_cache/sites.parquet` (86,150 sites, matches CyVerse).
- `run_lidar_cache.sh` now takes `BENCH`, `EAGLE_ENV` (conda prefix instead of pixi) and `WORKERS`; CyVerse defaults unchanged.
- Launched in tmux `als_cache` (64 workers, `--max-hours 7.3`): ~11 cookies/s after 3,000 sites, ~7.7 MB/cookie, so ~2.2 h / ~650 GB expected.
- Docs: CLAUDE.md (Delta machine section, status table), working doc status.

## 2026-11-12 - Clay NAIP fetch on Delta, PDAL thread fix, probe parallelisation and Slurm job

### Prompt

pixi is installed; kick off the NAIP embedding fetch and probing. Follow-ups: is the NAIP task slow only once (data ingestion)? Parallelise the probe and run probes as a Slurm job on a CPU node (new compute policy in AGENTS.md).

### Actions

- Built the pixi env `envs/eagle-bench` on Delta; restarted the lidar cache on it.
- Lidar cache slowdown (11 → 7 cookies/s, load 517): PDAL `readers.ept` sized its thread pool from the node's 128 hardware threads. New `EAGLE_PDAL_THREADS` option in `eagle_als.fetch`; `run_lidar_cache.sh` sets 4. Rate back to ~10-11 cookies/s while sharing the node.
- NAIP Clay: dry run, then full fetch of all tasks (32,593 files, 253 GB streamed, 14 min, 0 failed). Four tables without a registry radius used the 50 m default (no effect for Clay below ~130 m).
- Probe: the slowness is the 1024-d logistic-regression fits, not ingestion. `eagle_bench.probes._cv_grid` runs all (C, [species,] fold) CV fits in one parallel batch; verified identical scores to `cross_val_score`. New `scripts/baseline_eval/probe_delta.sbatch` (64 cores, 4 h); submitted the NAIP probe as job 23826684 and stopped the in-session run.

## 2026-11-12 - Fix the PDAL noise filter, retry rejected cookies

### Prompt

Fix the noise filter and retry the rejected (sites rejected for implausible elevation range).

### Actions

- `eagle_als.fetch.NOISE_FILTER`: `filters.expression` dropping classes 7 and 18 (the old ORed `filters.range` kept every point); used by `fetch._fetch_region` and `eagle_als.coreg.data` (same bug). Verified on a rejected site: 29,858 class-7 points kept before, 0 after.
- `run_lidar_cache.sh --retry-errors`: all 46 rejected sites fetched; eval cache now 82,160 ok / 3,892 empty / 98 too few / 0 errors.
- Earlier cookies still hold noise points; downstream drops stay. Follow-up: `scripts/3dep/dataset.py` (dropped class 7 only) now uses `NOISE_FILTER` too.

## 2026-11-12 - Single torch linear probe for all probing

### Prompt

Use a single torch linear layer as the universal, efficient probe for all probing experiments (consistency matters more than matching sklearn). Then cancel the Slurm probe job and run the probes on the interactive node; commit.

### Actions

- New `src/eagle_als/linear_probe.py` (`fit`, `fit_select`, `LinearProbe`): nn.Linear, full-batch L-BFGS, class-balanced, masked NaN labels, l2 grid 1e2..1e-5 by 3-fold CV. `eagle_bench.probes`, `eagle_als.probe.probe_scores` and `eagle_als.probe_table` (regression, presence) now use it; sklearn LogisticRegression / RidgeCV and `fit_presence_logistic` removed. `pytorch-cpu` added to `envs/eagle-bench`.
- Checks: synthetic data vs sklearn (same scores within 0.004); the first grid (max l2 0.1) gave OFO R2 -1.2, so the grid was extended to 1e2.
- Slurm probe job cancelled; NAIP Clay probe running in tmux `naip_probe` on the interactive node (32 threads).
- Earlier results from the sklearn probes (AEF, location, SatCLIP) need rerunning to be comparable.
- NAIP Clay probe of all 15 tasks finished in 40 min on the interactive node (32 CPUs); results in `results/naip_clay/` and the working doc.

## 2026-11-12 - ForPT and lidR speed tests on Delta; cookie coverage QC

### Prompt

Test the speed of ForPT embedding with a short GPU job and of the lidR metrics on CPU. Follow-ups: why do some cookies have 0 points in the 50 m disc; flag cookies with fewer than 50% of the expected lower bound of points; edge cases accepted if documented.

### Actions

- Installed `envs/lidr` and `envs/litept-gpu` with pixi on Delta; removed the tracked, Bridges-2-only `envs/litept-gpu/.pixi/config.toml` and `.pixi/envs` symlink (a project-local config overrides every machine); the install location is now a per-cluster user setting, documented in the env's pixi.toml.
- ForPT weights downloaded to `$WORK/benchmarking/forpt_weights/`; `04_embed_forpt.py --weights`; new `scripts/baseline_eval/embed_forpt_delta.sbatch` (one A100, GPU utilisation logged). Test job 23828507: 1,491 of 1,500 cookies at ~5.5 cookies/s, GPU ~47% busy.
- `05_lidr_metrics.py --workers`: batches in parallel (R was 1.4 s/cookie single-threaded): 14 cookies/s with 28 workers.
- The 9 ForPT failures had no point in the disc: sites at collection edges (footprint polygon contains the site, the point cloud does not). New `eagle_als.cookie_qc` + `scripts/baseline_eval/10_cookie_qc.py`: 1,702 of 82,160 cookies below 50% of the 3DEP minimum, 436 empty. User: accept and document (match.py docstring, CLAUDE.md known data issues, working doc).

## 2026-11-12 - Clean up the working doc and README

### Prompt

The benchmarking working doc starts with mostly stale notes: clean it up (original notes can go where no longer needed); make sure README.md is up to date.

### Actions

- `benchmarking_working_doc.md` reorganised: open questions, next steps, user decisions, feature-set table, results, known data issues, condensed dated log, AEF diagnostics plan. Removed the superseded custom-metrics proposal and stale status notes (e.g. "PDAL blocked", "noise filter: your call"); answered questions folded into Decisions; open questions (missing registry radii, 50 vs 100 m lidar disc) listed at the top.
- `README.md`: benchmark described as 15 tasks / 10 datasets; new "Baseline benchmark" section (probe, feature sets, lidar cookies, envs, where results are); pointers to the working doc / CLAUDE.md; validation probe is now the shared torch linear probe; ForPT code is released.
- `scripts/baseline_eval/README.md`: probe description updated to the torch probe.

## 2026-11-12 - Lidar features at the task radii (capped at 100 m); full ForPT and lidR runs

### Prompt

Document the choice to cap lidar at 100 m radius for this eval run, and launch Slurm jobs for ForPT and lidR (a CPU node with many CPUs is fine). Earlier: one radius per task across comparisons (point-only feature sets excepted); missing registry radius = 50 m default.

### Actions

- `eagle_als.registry`: `DEFAULT_RADIUS`, `table_of_task`, `table_radius`, `task_radius` (shared; `09_fetch_naip_clay.py` uses `table_of_task`). `eagle_bench.tasks`: `LIDAR_MAX_RADIUS = 100`, `lidar_radius(task)`, `lidar_site_radii()` (every (cookie, radius) pair; 626 sites need two radii).
- `04_embed_forpt.py`, `05_lidr_metrics.py`: `--radius-m task` (and `--radii` to split work) writes one directory per radius (r15, r30, r50, r100). `02_linear_probe.py --embeddings '<dir>/r{radius}...'` picks each task's directory (pooling label `cookie_r<R>m`).
- Smoke test (40 cookies per radius): lidR ~7 core-s per 100 m cookie vs ~1.2 at 50 m. New `lidr_metrics_delta.sbatch` (96 cores, 3 h, <= 288 CPU-h).
- Submitted: lidR 23829139; ForPT 23829140 (r15/30/50, 4 h) and 23829141 (r100, 16 h) on gpuA100x4 (<= 20 GPU-h).
- Decision recorded in the working doc (Decisions) and CLAUDE.md status.

## 2026-11-12 - Pre-training working notes moved to training_working_doc.md

### Prompt

Agents do not keep the claude.ai working-notes artifact up to date, and CLAUDE.md covered only benchmarking. Ingest the artifact into a local `training_working_doc.md`, bring it up to date, and update CLAUDE.md and README.md.

### Actions

- New `training_working_doc.md`: status table, plan, Bridges-2 env, streaming data design and measurements, eval datasets/registry notes, in-training validation, results (checkpoint scores, `ssl_s_2gpu_2` at step 9,200), model and ForPT differences, alternative architectures, next steps, the user's future ideas, dated log. Corrected for later changes (VegBench, SatBird rework, sPlotOpen dropped, leaf-on season rule, registry-based EVAL_SITES, frozen splits incl. the NLCD re-split, `probe_table`, torch linear probe, ForPT code release, noise filter fix). Run state after 2026-10-09 is marked unverified: /ocean is not mounted on Delta.
- `CLAUDE.md`: now a handoff for both workstreams (table of workstreams and docs, shared components, a Bridges-2 pre-training section). `README.md`: notes list, `probe_table` paragraph, pointer to the training doc in "Planned experiments". `AGENTS.md`: points to the two local docs instead of the artifact.

## 2026-11-24 - Status check of the jobs launched 2026-11-12; docs updated

### Prompt

An agent launched tasks that may have completed without the tracking being updated: check what is done and update the documentation.

### Actions

- Torch-probe reruns of alphaearth_center, location_rff, satclip_l10/l40 had finished on 2026-11-12 but were not committed: results committed; comparison table (all five non-lidar feature sets, min_count=20) added to `benchmarking_working_doc.md`. AlphaEarth is best on 14 of 15 tasks (location wins butterflies).
- ForPT embeddings complete at all radii (jobs 23829140, 23829141): r15 875, r30 6,061, r50 25,227, r100 51,533 rows; 131 empty-disc failures (edge sites). Probe not yet run.
- lidR job 23829139 failed after 2 min on 2026-11-13 (`[terrain] too few values for writing` in `lidr_metrics.R`); r15 done, r30 6,041 of 6,099. Needs a fix to the terrain step before resubmitting.
- `envs/satclip` (pixi manifest + lock, used for the SatCLIP probes) added with the same `.gitignore` as the other envs.
- CLAUDE.md status table and the working doc (status, next steps, log) updated.

## 2026-11-25: status check (ForPT probe, lidR)

- ForPT probe finished all 15 tasks but crashed writing `summary.md` (no `tabulate` in `envs/litept-gpu`); wrote `summary.md` and the unified summary with `envs/eagle-bench`; ForPT column added to the comparison table in `benchmarking_working_doc.md`.
- lidR job 24522657: r50 done, r100 OOM-killed after 1,320 cookies; resubmitted as 24526193 with `--workers 64 --batch 2`.
- CLAUDE.md status table and the working doc updated.

## 2026-11-28: BLM AIM ingestion rebuilt as numbered scripts; grouped regression reporting

### Prompt

Review the BLM AIM ingestion against `DATASET_INGESTION.md`; revise it to match the other datasets (numbered scripts, README explaining terms such as PSU and LMF, id and a 22.9 m radius in the registry, keep the split, no target choice or special cases in `tasks.py`). Targets revised by the user to 8 (cover and gap > 1 m, heights, richness), reported per target and as group means instead of one macro-average. Confirm that the re-download only added 2025.

### Actions

- `data_cleaning/blm_aim/`: `01_download.py` (BLM GBP hub item, hashes, item record), `02_extract_plots.py` (NAD83 -> WGS84 via `eagle_als.crs`, units in column names, empty columns dropped, GapCover NaN where no canopy-gap records, derived `GapCover_101_plus`, gap-definition check), `03_filter_split_match_als.py` (filters, `unit_split` by PSU, `match_3dep`, year-gap counts), `04_export.py`, `targets.yaml` (the target decision, with groups), `README.md`, `catalog/`. The exploration notebook is marked superseded.
- Re-download check: the current item has 24,024 visits (2,275 from 2025); for the 9,233 old rows all indicator values, coordinates, products, `als_site_id` and the split are identical. New eval table 9,911 rows (+678 from 2025).
- `datasets/BLM_AIM_eval/` (parquet, `targets.csv`, split counts, figures, README) replaces `datasets/BLM_AIM/BLM_AIM_plots.gpkg`. Registry: id `PrimaryKey`, radius 22.9, `targets`.
- `eagle_als.registry.targets` / `target_groups`; `eagle_bench.tasks` generic `_regression` (BLM special cases removed); `probes._regression` adds `r2__<group>`; `02_linear_probe.py` and `07_unified_summary.py` report groups and per-target R2. Tested with throwaway features.
- Not done: feature extraction for the new rows / radius and the blm_aim probes (working doc next step 0).

## 2026-11-29: lidR stdmetrics completion check; usage documentation

### Prompt

The user ran the lidR stdmetrics job and did not know where it reports completion; the second job (24730284) was not
meant to run at a fixed 50 m; asked for better documentation of script usage and an up-to-date feature-set table.

### Actions

- Job 24526193 confirmed complete (r100 50,215 cookies, no failed batches); rows r15 875, r30 6,061, r50 24,171, r100 51,533.
- The 5,793 r50 shards of the argument-less job 24730284 (57,553 sites of non-50 m tasks) moved to
  `$WORK/benchmarking/trash/lidr_r50_fixed50_job24730284` after checking none belongs to a 50 m table.
- `05_lidr_metrics.py` and `04_embed_forpt.py`: `--radius-m` defaults to `task`; 05's docstring explains the normal run,
  completion checks and the fixed-radius hazard. `lidr_metrics_delta.sbatch`: defaults `--radius-m task --workers 64 --batch 2`,
  header documents output, log and completion.
- `scripts/baseline_eval/README.md`: table of each step's normal command, output and "finished when" check.
- Working doc (feature-set table, next steps, log) and CLAUDE.md status updated.

- Follow-up prompt: improve the documentation of each baseline feature set and task; the baseline_eval README was out of
  date. `scripts/baseline_eval/README.md` rewritten (design summary, task table linking each dataset's README, feature-set
  descriptions, run table, results pointer to the working doc); old hand-off and check sections removed. Found that the
  lidR features include intensity metrics and `n`/`area` despite the "no intensity" decision: open question in the working doc.

## 2026-11-29: gain beyond location; lidR and location-gain probes submitted

### Prompt

Implement block-scaled "features + location" probing with the reasoning documented in the probing script, then run the
probes (including lidR) as batch jobs, not on the login node.

### Actions

- `eagle_als.linear_probe`: `col_weight` (default off) and `block_weights`; `eagle_bench.location` (shared RFF);
  `eagle_bench.probes.evaluate_gain` (same rows, paired cluster bootstrap); `02_linear_probe.py --with-location`
  (docstring explains same-row comparison, block scaling, bootstrap, interpretation). Synthetic checks passed.
- Restored the `#SBATCH` lines of `lidr_metrics_delta.sbatch` (lost in this morning's header rewrite).
- Submitted: lidR r22.9 for blm_aim (24751535); lidR probes with/without terrain, with/without location (24751537/38/40/41,
  after 24751535); alphaearth_center, naip_clay, forpt with location (24751529/30/31).


## 2026-11-29: OFO trees rebuilt as one 30 m disc per plot

### Prompt

Review the OFO trees ingestion and the evaluation metrics; then: targets live, snag, conifer and hardwood basal area,
average tree size, large-tree density (DBH > 75 cm), top height, live tree density; survey unit one standardized 30 m
disc per plot (not whole plots, not several discs per plot).

### Actions

- `data_cleaning/ofo/01_build_plots.py` (filters, tree cleaning, species groups, disc metrics, 3DEP match), `02_export.py`,
  `targets.yaml`, README, `catalog/` -> `datasets/OFO_trees_eval/` (109 plots; README, targets.csv, split counts, figures,
  `ofo_all_plots.parquet`).
- Registry entry points at the new table with `targets`; new optional `exclude_path` (all 287 plots excluded from
  pre-training); `eagle_bench.tasks` ofo_trees uses the generic regression loader; `check_lidar_sources.py` preset updated.
- `envs/eagle-bench`: openpyxl added by the user (FIA species list).
- Check probes (AEF, lidR) on the new task run and deleted; docs updated (both working docs, CLAUDE.md).

## 2026-11-29: job check, light probe

Prompt: check the probe/lidR jobs; commit results, run the ForPT r22.9 embedding; why are probes slow; add a light probe
(keep rare classes, features only, one fit, no l2 tuning).
- alphaearth_center+loc, naip_clay+loc committed; forpt+loc failed at blm_aim (no ForPT r22.9); lidR r22.9 timed out
  (30 min limit). Resubmitted ForPT r22.9 embedding 24782376, lidR 24782437 + probes 24782438-41, forpt+loc 24782442.
- `02_linear_probe.py --light [--l2 1e-2]` -> `results/light/<model>/`, `07_unified_summary.py --light`.

## 2026-11-29: light probes in a 1 h interactive job; per-target reports

Prompt: use the 1 h interactive job (8 CPUs, 16 GB) to finish and report the light probes; check longer jobs; report
per-target metrics as well as macro averages (distribution + best/worst classes for many-target tasks); AEF diagnostics
not now; `tabulate` added to `envs/litept-gpu` by the user.
- Light probes run in the interactive job (batch copies 24782601-03 still pending, never started): alphaearth_center,
  naip_clay, forpt (all tasks), lidr_std_terrain and lidr_std (all but blm_aim: lidR r22.9 incomplete, 24782437 pending),
  location_rff (`06_location_baseline.py --light`, new). Logs `$WORK/benchmarking/logs/light_<model>_i.log`.
- `11_per_target_report.py` (called by `07_unified_summary.py`) -> `results[/light]/per_target.md`.
- `07_unified_summary.py`: one column per model when the pooling names only the radius (NAIP, cookie features).
- Cancelling the batch jobs was blocked by the permission classifier; 24782601-03 and lidR r22.9 (24782437) then ran
  (same light results); 24782604/05 pending.
- lidR r100 features are 25,240 small parquet files: loading takes ~15 min on /work; compaction proposed.

## 2026-11-30: lidR light probes with blm_aim r22.9

Prompt: rerun the lidR light probes with the new blm_aim r22.9 rows (1 h GPU interactive job).
- Not needed: batch jobs 24782604/05 (lidr_std, lidr_std_terrain, all tasks incl. blm_aim r22.9) completed 03:26 and the
  user committed their results (afe3162); other tasks' numbers unchanged. Filled the blm_aim lidR cells of the light
  table (mean r2 lidR 0.114, +terrain 0.210; woody height 0.55-0.56, cover <= 0.25), updated the working doc and CLAUDE.md.

## 2026-11-30: docstrings and comments across src/ and scripts/

Prompt: the script and src files lack docstrings and comments; add function docstrings (e.g. tasks.py) and, in scripts, a
comment on what a call into an external module returns; keep it readable, not bloated.
- Added docstrings to every undocumented function/class in `src/eagle_bench`, `src/eagle_als` (incl. `coreg`) and
  `scripts/{baseline_eval,litePT,naip,3dep}`, `scripts/validate_datasets.py`; comments on what cross-module calls return
  in the scripts (e.g. `load_task`, `probes.evaluate`, `aef.extract`, `load_cookie`, `read_manifest`, `lidar_site_radii`).
  Section comments in `tasks.py`. Skipped: vendored `src/litept`, docs-site template scripts, trivial dunder methods.
- Verified: all changed files compile; ASTs identical apart from docstrings except one line split in `04_embed_forpt.py`
  (`prep`); `load_task('ofo_trees')` + a light probe run in the eagle-bench env.
- Fixed the stale usage block in `naip_clay.py` (named `process_file` / `merge`, which do not exist). Rule added to AGENTS.md.


## 2026-11-30: interactive results page

Prompt: explore the probe results in a table whose task scores expand into per-target results; HTML, synced via git,
openable on another device.
- `scripts/baseline_eval/12_results_html.py` -> `results/results.html` (self-contained, offline): light and full probe
  views, task rows x model columns, expandable per-target tables. Called at the end of `07_unified_summary.py`.
  Smoke-tested with node (DOM shim): all tasks expanded in both views, sorting and "show all" run.


## 2026-11-30: compact the lidR feature shards

Prompt: resolve next step 3 of the benchmarking working doc (merge the small lidR feature shards).
- `scripts/baseline_eval/13_compact_shards.py`: merges a dir's part_*.parquet into one file (checks unique
  als_site_id, read-back equality), swaps it in, moves the old shards to `$WORK/benchmarking/trash`.
- Ran it on `features/lidr_stdmetrics/r{15,22.9,30,50,100}` (33k files -> 5); r100 loads in < 1 s instead of ~15 min.
- `05_lidr_metrics.py`: buffered output, `--part-rows` (default 5000) rows per part instead of one file per batch.

## 2026-11-30: distribution charts in the results page

Prompt: a visual next to the tables: mean and distribution of per-target scores per target group across feature sets.
- `12_results_html.py`: each expanded task gets an inline-SVG strip plot (one row per feature set, a dot per target,
  IQR box + median, mean diamond with the value printed; one panel per target group for blm_aim / ofo_trees; dashed
  chance / zero line; hover tooltip with target, value, n_test). Follows the panel's metric and filters. Layout checked
  by rasterising the generated SVG (blm_aim, bbs_occurrence).

## 2026-11-30: one directory for all derived features

Prompt: keep the derived features in one dedicated directory that can be copied as is and passed to the probe
scripts as one argument (to run the probes on a laptop).
- Moved alphaearth, naip_clay (pooled), forpt, lidr_stdmetrics and the SatCLIP checkpoints under
  `$WORK/benchmarking/features/` (repo symlink `datasets/raw/features`).
- `src/eagle_bench/feature_sets.py`: features dir (`--features-dir` > `$EAGLE_FEATURES` > `datasets/raw/features`) and
  the model -> path/pooling/exclude table. `02_linear_probe.py --features <name>`, `08_satclip_probe.py` finds its
  checkpoint; producers default to the features dir; `09_fetch_naip_clay.py --pooled-out`.
- Docs: `scripts/baseline_eval/README.md` ("Feature storage and running probes on another machine"), CLAUDE.md,
  working doc. Smoke-tested all five feature sets (results unchanged).


## 2026-11-30: SatBird USA summer ingested and posted to HF; VegBench README

Prompt: ingest SatBird summer and post it to HF; write the VegBench README (BBS/butterflies cleanups go to another agent).
- `data_cleaning/satbird/00_fetch_season.sh` (the 2026-11-29 Drive streaming fetch, now in the repo) and
  `00_build_hf_season.py` (HF layout: hotspots.parquet with split + probs from targets/*.json; original CSVs, species
  list, range maps, stats). Uploaded USA_summer to HF `sammlapp/SatBird-labels` and filled its README counts.
- Ran `01_download.py` (both seasons), `02_filter_and_match_als.py USA_summer`, `03_export.py USA_summer`:
  `datasets/SATBIRD_USA_summer_eval/` (108,298 hotspots) + README; catalog CSVs for USA_summer.
- `datasets/VegBench_eval/README.md`.
- Not done: registry entry / benchmark task for satbird_summer (it would also extend the pre-training exclusion),
  cookies and features.


## 2026-11-30: SatBird summer registered; cookies and features submitted to Slurm

Prompt: resume SatBird USA-summer ingestion; exclude it from in-training eval; ingest cookies and generate features
for all feature sets (long tasks to Slurm).
- `datasets/registry.yaml` `satbird_summer` (radius 300), task `satbird_summer_occupancy` in `eagle_bench/tasks.py`,
  `03_lidar_sites.py` priority. No `eval_tasks` entry (user).
- Site table rebuilt (63,203 cookies to fetch, incl. 635 unfetched BLM AIM sites). New
  `scripts/baseline_eval/lidar_cache_delta.sbatch`, `naip_clay_delta.sbatch`. Submitted cache 24805576, NAIP 24805578,
  ForPT 24805579 and lidR 24805580 (after the cache).
- AEF (after the user authenticated Earth Engine on Delta): 36,257 new points in 72 s; all task points covered.


## 2026-11-30: light probes with gain beyond location; results page gain mode

Prompt: in a new 1 h interactive GPU job, run the light probes with the flag for added benefit over location; then
update the HTML results page for the light probe with the gains over location.
- `02_linear_probe.py`: `--light` now combines with `--with-location`; `probes.evaluate_gain(l2=...)`. With a fixed l2
  the block weights are rescaled (sqrt(D/2)) so the concatenated probe is not over-penalized (CV absorbed this before).
- Ran all 5 feature sets (AEF centre, NAIP Clay, ForPT, lidR +/- terrain) on the A100 (job 24805434), ~12 min total:
  `results/light/<model>+loc/`. Gains table in the working doc.
- `12_results_html.py`: "Gain over location" mode (gain + 95% interval per task, interval plot and score table on
  expand). README and CLAUDE.md updated.

## 2026-11-30: tuned light-probe l2 for ofo_trees

Prompt: tune the l2 for OFO, then make the light probe use that l2 for OFO.
- `14_tune_light_l2.py`: one l2 per task shared by all feature sets, from repeated 3-fold CV on train rows; writes
  `scripts/baseline_eval/light_l2.yaml`. `probes.light_l2(task)` reads it (default 1e-2); `02_linear_probe.py --light`
  and `06_location_baseline.py --light` use it unless `--l2` is passed.
- `light_retune_delta.sbatch`: tuning + all light reruns, submitted as job 24806293 (interactive GPU job had ended).

## 2026-12-01: dataset overview page

Prompt: find the visualization page summarizing each benchmark dataset (probably never built); then build it.
- Not found in the repo, logs, git history or claude.ai artifacts.
- `scripts/baseline_eval/15_datasets_html.py` -> `datasets/overview.html`: one self-contained page, a card per registry
  table (site map by split on a CONUS outline, survey years, radius, split rule, CRS, notes, README and figure links) and
  per task the class counts / species prevalence (sortable, filterable) or regression target histograms, all from
  `eagle_bench.tasks.load_task`. README, CLAUDE.md and the working doc updated.

## 2026-12-01

### Prompt

User: an agent reported that the BBS task is per site-year; switch to aggregated across years, one occurrence record per site. Inspect the README, ingestion protocol, ingestion scripts and benchmarking working doc. Then: run probes on the Mac, drop hybrid and slash taxa in the ingestion script, keep the survey year (mean is fine if documented) and the lidar collection year as separate columns; run the light probes with the over-location comparison so the results are up to date.

### Actions

- Added `data_cleaning/bbs/01_route_table.py`, `data_cleaning/bbs/README.md`, `datasets/BBS_eval/` (table, species summary, README); removed `route_presence.py` and `BBS_route_presence.parquet`.
- `datasets/registry.yaml` (bbs entry) and `src/eagle_bench/tasks.py` (`_bbs`) now read the route table.
- Re-extracted AEF (464 points) and NAIP (all 2,788 routes) at the new keys; ran light probes with and without `--with-location` for AEF, NAIP, ForPT, lidR (+/- terrain), light location baseline; spliced the BBS rows into the existing results; rebuilt summaries and `results.html`.
- Updated `scripts/baseline_eval/README.md`, `benchmarking_working_doc.md`, `CLAUDE.md`.
