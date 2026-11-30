# VegBench: California vegetation surveys with 3DEP lidar

A vegetation-type classification task. Each row is an expert vegetation survey from California (CDFW dataset DS1020,
as packaged in the VegBench benchmark), labeled with its US National Vegetation Classification (USNVC) type at every
level from formation class to association. Each survey is tied to the 3DEP lidar product collected closest in time,
within 3 years. VegBench's published train / val / test split is kept as given.

Built by `data_cleaning/vegbench/01_match_als.py`. That folder's [README](../../data_cleaning/vegbench/README.md) has
the year-gap trade-off, the class counts per level and split, and the label-turnover analysis at revisited locations.
Raw input: `datasets/raw/vegbench/benchmark_splits/VegBench/VegBench.csv` (42,393 surveys, 1978-2023; gitignored).
Where and when that file was obtained is not recorded in the repo yet. Coordinates are EPSG:4326 per the VegBench
data card, which also gives EPSG:3310 x/y (registry: `crs_status: verified`).

## Files

| file | contents |
|---|---|
| `vegbench_eval.parquet` | one row per survey: 10,455 rows, 34 columns |
| `figures/01_label_turnover.png` | label agreement at revisited locations, per USNVC level and years between visits (`02_label_turnover.py`) |
| `figures/02_class_counts_rank.png`, `03_class_counts_coarse.png` | rank-abundance per level and split; per-class counts for the six coarsest levels (`03_class_counts.py`) |

Class counts per level and split are in `data_cleaning/vegbench/catalog/class_counts_by_split.csv` (summary in
`class_counts_summary.csv`).

## Columns

| column | meaning |
|---|---|
| `survey_point_id` | unique row id (VegBench) |
| `source_survey_id`, `ProjectCode` | the survey's id in the source data and its project (67 projects) |
| `SurveyType`, `SurveyDate` | survey protocol (Rapid Assessment 4,056, Accuracy Assessment 2,427, Releve 1,814, Reconnaissance 1,099, others under 200 each) and date (string) |
| `year` | survey year (2002-2023 in this table) |
| `lat`, `lon` | WGS84 decimal degrees |
| `split` | VegBench's split: `train` 6,208, `val` 937, `test` 3,310 |
| `test_type` | for test rows: `strat` (883; stratified hold-out of project / alliance proximity components) or `acc` (2,427; accuracy-assessment surveys). Null otherwise |
| `test_split` | bool, True for both test sets, False for train and val (registry split column) |
| `holdout_reason`, `proximity_component_id` | how VegBench assigned the row to its split (`project_alliance_stratified_proximity_component_<train/val/test>` or `survey_type_accuracy_assessment`), and the proximity component (262 distinct ids; null for most rows) |
| `survey_formation_class` ... `survey_association` | USNVC label at each level: formation class, formation subclass, formation, division, macrogroup, group, alliance, association. Association is null for 35% of rows |
| `survey_alliance_ca_code`, `survey_association_ca_code` | California codes of alliance and association |
| `survey_calveg_*`, `survey_cwhr_*`, `survey_whr13_*` | crosswalks to CalVeg, CWHR and WHR13 (codes and names) |
| `product_name_AWS`, `collection_year_AWS` | the 3DEP project covering the survey whose collection year is closest to `year`, and that year |
| `year_diff_AWS`, `signed_year_diff` | absolute gap (0: 2,477 rows, 1: 4,244, 2: 2,002, 3: 1,732) and lidar year minus survey year |
| `als_site_id` | `<product>__<lat>_<lon>`, the cookie id in the lidar cache. 43 surveys share one with another survey |

## How the table was built

| step | surveys |
|---|---|
| VegBench benchmark | 42,393 |
| covered by a 3DEP footprint with a collection year | 37,380 |
| lidar within 3 years of the survey (`year_diff_AWS <= 3`) | **10,455** |

Most surveys predate the lidar (median gap 8 years among covered surveys), hence the large drop. The counts for a
maximum gap of 0-5 years, overall and per split, are in `data_cleaning/vegbench/catalog/year_gap_counts*.csv`. All
37,380 covered surveys, with their gaps, are kept in `datasets/raw/vegbench/derived/vegbench_als_covered.parquet`, so
another maximum gap can be applied later.

## Recommended use

- The benchmark tasks (`eagle_bench.tasks`) are `vegbench_formation`, `vegbench_division`, `vegbench_macrogroup` and
  `vegbench_group`: train on `train`, score on `test` (both test types together), and leave `val` unused. Classes
  that are too rare are dropped at evaluation (`min_count`), not in the table.
- Report `strat` and `acc` separately when the difference matters: `acc` is larger, comes from only 10 projects
  (DOLO, OC and SSNF are 65% of it), and VegBench's split guarantees differ between the two.
- Levels down to macrogroup have enough rows per class. From group down, the long tail leaves few classes with enough
  test rows. Alliance, VegBench's primary target, has 33 classes with at least 20 rows in train and in test. 13
  alliances and 71 associations occur in test but not in train.

## Caveats

- **Test share 0.32**, not the repo's usual 0.5, because the published split is kept. `validate_datasets.py` warns
  about it; that is expected.
- **Lidar and survey dates differ by up to 3 years in either direction**: the lidar is older than the survey in 44%
  of rows, newer in 32%, and from the same year in 24%. Vegetation may have changed in between.
- **Labels are not perfectly repeatable.** At locations surveyed twice, 15% of alliances (24% of associations) differ
  already after one year, mostly from different crews, protocols and boundary cases. Coarse levels are stable
  (formation class 97% agreement). This is a rough ceiling on agreement at fine levels; details in the cleaning README.
- Survey protocols range from releves to rapid assessments and field markers, so location precision and label
  quality vary by `SurveyType`.
