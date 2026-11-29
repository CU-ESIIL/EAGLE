# OFO ground-reference trees -> `ofo_trees` evaluation task

## Source

Open Forest Observatory (OFO) ground-reference data: plot polygons with metadata and stem-mapped trees, layers
`ofo_ground-reference_plots_v5` (287 plots) and `ofo_ground-reference_trees_v5` (64,295 trees), plus the FIA tree species
list v9.5 (2024-10; https://research.fs.usda.gov/programs/fia/forestdefinitions). Copied by the user to
`datasets/raw/OFO_trees/` on 2026-11-28 (gitignored); sizes and SHA-256 in `catalog/source_files.csv`.
The GeoPackages were downloaded on 2026-09-14 from Zenodo, https://zenodo.org/records/22731179.

CRS: both GeoPackages are EPSG:4326 (read from the files). `plot_lat`/`plot_lon` were swapped for 112 plots
(`plot_lat` < -90); fixed. `catalog/crs_check.csv` after the fix: all 287 inside the US box.

## Run order

```
pixi run --manifest-path envs/eagle-bench python data_cleaning/ofo/01_build_plots.py   # plots, disc metrics, 3DEP match
pixi run --manifest-path envs/eagle-bench python data_cleaning/ofo/02_export.py        # eval table, targets.csv, figures
```

Targets are chosen in `targets.yaml`; after editing it rerun `02_export.py` and the probes.
`create_ofo_eval_task.ipynb` is the original exploration (superseded; its table `datasets/OFO_trees/plots_w_als.*` was deleted 2026-11-29 and remains in git history).

## Survey unit and filters

One 30 m disc per plot at the plot centre (user, 2026-11-29): the same footprint as the features, and no tiny plots.
Whole-plot footprints may be revisited later (working doc, 2026-11-29 proposal).

| step | plots | dropped | why |
|---|---|---|---|
| raw | 287 | | |
| stem-mapped (>= 90% distinct tree coordinates) | 279 | 8 | metrics need tree positions; OHDS2024 records many trees per point |
| 30 m disc inside the plot polygon (1 m tolerance) | 142 | 137 | nothing was measured outside the plot; most plots are 0.04-0.3 ha |
| covered by a 3DEP product | 134 | 8 | |
| year gap <= 3 | 116 | 18 | protocol default (`catalog/year_gap_counts.csv`: N=0..5 gives 4, 73, 106, 116, 125, 126) |
| at least one target (02_export) | 109 | 7 | WADNR2023 has no live/dead status |

## Tree rules

- DBH (cm) > 500 set to NaN (3 trees: 2,296, 894, 686 cm; next largest 272 cm). Heights > 85 m set to NaN except redwood /
  giant sequoia (3 trees: 132 m white fir with 25 cm DBH, 101 m sugar pine, 88 m ponderosa/Jeffrey pine).
- Growth forms `tree` and `intermediate`; `shrub` left out.
- DBH metrics use trees >= 25.4 cm: VP2022, TNC2023 and FOCAL record nothing smaller (min_dbh 25.0-25.4 cm).
- Live = `live_dead` L, dead = D; other values (WADNR2023: all missing; a few `M`/`0`) are unknown status.
- Conifer / hardwood: FIA species code < 300 = softwood. Codes absent from the FIA list or matched to the wrong species are
  set in `GROUP_OVERRIDES` (`01_build_plots.py`): notably `PIRA` = Monterey pine in OFO but "bayrumtree" in the FIA list,
  `NODE3` = tanoak, `PIPJ` = ponderosa/Jeffrey pine. `UNK or UNCL` = unknown. Full table: `catalog/species_groups.csv`.
- A target is NaN when the disc cannot support it (10% thresholds): > 10% of trees without DBH, > 10% of basal area
  without live/dead status, > 10% of live basal area of unknown species (conifer/hardwood), plot without snags
  (snag BA), `height_measured` != 1 or < 90% of live trees >= 25.4 cm with a height (top height). QMD needs >= 3 trees.

## Outputs

- `datasets/raw/OFO_trees/derived/plots_disc30.parquet` (all year gaps), `plots_all.parquet` (287 plots, fixed coordinates)
- `datasets/OFO_trees_eval/` (see its README): eval table, `targets.csv`, split counts, `ofo_all_plots.parquet` (pre-training
  exclusion of all 287 plots via the registry `exclude_path`), figures
