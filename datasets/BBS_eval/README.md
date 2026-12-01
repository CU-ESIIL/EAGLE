# BBS route-level species occurrence evaluation table

North American Breeding Bird Survey (BBS) routes matched to 3DEP lidar collected within 3 years of the surveys. **One row per route**: the label of a species is 1 if it was counted at stop 1 in **any** of the route's pooled survey years, else 0. One route = one lidar cookie (the route start point), so every label refers to the one lidar product in its row. Built by [data_cleaning/bbs/01_route_table.py](../../data_cleaning/bbs/README.md) from the route-year table `datasets/BBS/BBS_train_test_als_available.parquet`.

(Before 2026-12-01 the task had one row per route-year, 12,934 rows, with each cookie repeated about 4.6 times. Place-level datasets pool visits first: `data_cleaning/DATASET_INGESTION.md`.)

## Files

| file | contents |
|---|---|
| `bbs_eval.parquet` | 2,788 routes (1,386 train / 1,402 test), 14 metadata columns + `RouteID` + 444 `occ__<species>` columns |
| `species_summary.csv` | per species: routes present in train and test, prevalence in each. 134 species have >= 20 presences and absences in both splits |

## Columns

| column | meaning |
|---|---|
| `RouteID` | BBS route id as in the source (e.g. `124_93_066`); unique |
| `lat`, `lon` | route start point, WGS84 (from BBS `Routes.csv`; datum not stated) |
| `year` | **survey year of the route = rounded mean of its survey years** (int). Used as the reference year for annual imagery (AlphaEarth, NAIP) |
| `year_mean`, `first_year`, `last_year`, `n_years` | the survey years pooled into the labels (2003-2025; median 5 years per route) |
| `product_name_AWS`, `collection_year_AWS` | the 3DEP project covering the route and **its lidar collection year** (kept separate from the survey year) |
| `year_diff_AWS` | `abs(year - collection_year_AWS)`; `year_diff_AWS_max` = largest gap over the pooled survey years (<= 3, the matching rule) |
| `als_site_id`, `als_n_points` | cookie id (`<product>__<lat>_<lon>`) and point count. 4 pairs of routes share a start point and so a cookie; 3 pairs are in the same split, 1 pair (`FL_Peninsular_FDEM_Desoto_2018`) straddles train and test |
| `test_split` | True = test. Unit split by route (not spatial blocks), carried from the source table |
| `occ__<species>` | 0/1, species counted at stop 1 in any pooled survey year |

## Caveats

- Labels are **stop-1 counts only** (the first of 50 stops), not whole-route counts; the lidar disc (150 m registry radius; cookies hold 100 m) covers the area around the route start.
- Pooling years makes "occurrence" mean "counted in some year within +/-3 years of the lidar", not "on the day of a survey". Abundance and effort (years pooled: `n_years`) are not modelled: routes with more years have more chances to see a species.
- **Dropped taxa (24 columns):** hybrids (`hybrid A x B`, `Brewster's Warbler (A x B)`), and subspecies/form records written `(Form) Species` (e.g. `(Oregon Junco) Dark-eyed Junco`). Their counts are not added to the parent species, so e.g. Dark-eyed Junco is under-recorded where observers entered a form. Species never counted on a matched route are dropped (646 -> 444).
- The raw BBS CSVs came from the user's OneDrive without a recorded source, version or date; the upstream notebooks (`bbs_to_parquet.ipynb`, `match_bbs_als_and_split.ipynb`) do not run as they are. Matching used the 3DEP product nearest 2026, then kept surveys within 3 years of it.
