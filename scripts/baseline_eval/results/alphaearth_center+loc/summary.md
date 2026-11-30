# alphaearth_center+loc: linear probe results

Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is outside the imagery years and uses the nearest available year. `score` is the macro average over classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species (AUROC, AP) or per-target (R2) value.

## multiclass (score = bal_acc)

| task                |   score | f1 range (per class)   |   min_count | pooling    |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   bal_acc |   macro_f1 |   acc |   chance |   n_classes |
|:--------------------|--------:|:-----------------------|------------:|:-----------|----------:|---------:|-----------------:|--------------------:|----------:|-----------:|------:|---------:|------------:|
| nlcd                |   0.688 | 0.50 - 0.82            |          20 | center+loc |       443 |      449 |                0 |               0.187 |     0.688 |      0.69  | 0.706 |    0.125 |           8 |
| nlcd                |   0.509 | 0.20 - 0.79            |           1 | center+loc |       443 |      449 |                0 |               0.187 |     0.509 |      0.476 | 0.502 |    0.067 |          15 |
| lfrdb_ecosys        |   0.554 | 0.11 - 0.89            |          20 | center+loc |      4041 |     3986 |                0 |               0.996 |     0.554 |      0.531 | 0.602 |    0.045 |          22 |
| lfrdb_ecosys        |   0.238 | 0.00 - 1.00            |           1 | center+loc |      4041 |     3986 |                0 |               0.996 |     0.238 |      0.184 | 0.297 |    0.009 |         112 |
| lfrdb_nvc_group     |   0.404 | 0.00 - 0.88            |          20 | center+loc |      4041 |     3985 |                0 |               0.996 |     0.404 |      0.37  | 0.417 |    0.037 |          27 |
| lfrdb_nvc_group     |   0.213 | 0.00 - 0.82            |           1 | center+loc |      4041 |     3985 |                0 |               0.996 |     0.213 |      0.153 | 0.248 |    0.009 |         114 |
| nps_vmi_macrogroup  |   0.461 | 0.00 - 0.96            |          20 | center+loc |      3441 |     2667 |                0 |               0.624 |     0.461 |      0.454 | 0.52  |    0.042 |          24 |
| nps_vmi_macrogroup  |   0.342 | 0.00 - 0.92            |           1 | center+loc |      3441 |     2667 |                0 |               0.624 |     0.342 |      0.297 | 0.419 |    0.018 |          57 |
| nps_vmi_group       |   0.505 | 0.00 - 1.00            |          20 | center+loc |      3441 |     2667 |                0 |               0.624 |     0.505 |      0.496 | 0.567 |    0.043 |          23 |
| nps_vmi_group       |   0.267 | 0.00 - 0.93            |           1 | center+loc |      3441 |     2667 |                0 |               0.624 |     0.267 |      0.229 | 0.368 |    0.01  |          96 |
| vegbench_formation  |   0.498 | 0.26 - 0.61            |          20 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.498 |      0.478 | 0.531 |    0.091 |          11 |
| vegbench_formation  |   0.376 | 0.00 - 0.60            |           1 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.376 |      0.326 | 0.493 |    0.062 |          16 |
| vegbench_division   |   0.479 | 0.15 - 0.60            |          20 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.479 |      0.426 | 0.479 |    0.062 |          16 |
| vegbench_division   |   0.408 | 0.00 - 0.62            |           1 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.408 |      0.338 | 0.457 |    0.048 |          21 |
| vegbench_macrogroup |   0.398 | 0.06 - 0.60            |          20 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.398 |      0.347 | 0.415 |    0.037 |          27 |
| vegbench_macrogroup |   0.326 | 0.00 - 0.61            |           1 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.326 |      0.263 | 0.346 |    0.026 |          38 |
| vegbench_group      |   0.34  | 0.00 - 0.65            |          20 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.34  |      0.302 | 0.352 |    0.024 |          41 |
| vegbench_group      |   0.269 | 0.00 - 0.67            |           1 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.269 |      0.188 | 0.281 |    0.014 |          73 |

## multilabel (score = mean_auroc)

| task                     |   score |   mean_ap | auroc range (per species)   | ap range (per species)   |   min_count | pooling    |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_auroc |   mean_prevalence |   n_species |
|:-------------------------|--------:|----------:|:----------------------------|:-------------------------|------------:|:-----------|----------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------:|
| bbs_occurrence           |   0.897 |     0.243 | 0.66 - 0.99                 | 0.01 - 0.85              |          20 | center+loc |      6450 |     6484 |                0 |               0.215 |        0.897 |             0.036 |         164 |
| bbs_occurrence           |   0.911 |     0.173 | 0.52 - 1.00                 | 0.00 - 0.92              |           1 | center+loc |      6450 |     6484 |                0 |               0.215 |        0.911 |             0.017 |         358 |
| butterflies_occurrence   |   0.724 |     0.622 | 0.54 - 0.95                 | 0.22 - 0.93              |          20 | center+loc |       136 |      129 |                0 |               0.343 |        0.724 |             0.408 |          51 |
| butterflies_occurrence   |   0.799 |     0.462 | 0.08 - 1.00                 | 0.01 - 1.00              |           1 | center+loc |       136 |      129 |                0 |               0.343 |        0.799 |             0.136 |         215 |
| snapshot_usa_occurrence  |   0.818 |     0.329 | 0.57 - 0.98                 | 0.02 - 0.95              |          20 | center+loc |      1595 |     1814 |                0 |               0     |        0.818 |             0.126 |          37 |
| snapshot_usa_occurrence  |   0.797 |     0.154 | 0.04 - 1.00                 | 0.00 - 0.95              |           1 | center+loc |      1595 |     1814 |                0 |               0     |        0.797 |             0.035 |         150 |
| satbird_winter_occupancy |   0.933 |     0.547 | 0.63 - 1.00                 | 0.02 - 0.96              |          20 | center+loc |     34327 |     6187 |                0 |               0     |        0.933 |             0.109 |         467 |
| satbird_winter_occupancy |   0.931 |     0.456 | 0.10 - 1.00                 | 0.00 - 1.00              |           1 | center+loc |     34327 |     6187 |                0 |               0     |        0.931 |             0.087 |         587 |

## regression (score = mean_r2)

| task      |   score |   r2__cover_gap |   r2__height |   r2__richness |   r2__basal_area |   r2__size_density | r2 range (per target)   |   min_count | pooling    |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|----------------:|-------------:|---------------:|-----------------:|-------------------:|:------------------------|------------:|:-----------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| blm_aim   |     nan |           0.598 |        0.418 |          0.368 |          nan     |            nan     | 0.37 - 0.68             |         nan | center+loc |      4650 |     4583 |              678 |               0.094 |     0.502 |           0.706 |           8 |
| ofo_trees |     nan |         nan     |        0.423 |        nan     |            0.299 |              0.125 | 0.06 - 0.42             |         nan | center+loc |        86 |       23 |                0 |               0     |     0.249 |           0.63  |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling    | group        | target                    |    r2 |   spearman |    rmse |   test_std |   n_train |   n_test |
|:----------|:-----------|:-------------|:--------------------------|------:|-----------:|--------:|-----------:|----------:|---------:|
| blm_aim   | center+loc | cover_gap    | TotalFoliarCover_pct      | 0.678 |      0.816 |  12.853 |     22.651 |      4650 |     4583 |
| blm_aim   | center+loc | cover_gap    | AH_ShrubCover_pct         | 0.561 |      0.763 |   9.077 |     13.702 |      4650 |     4583 |
| blm_aim   | center+loc | cover_gap    | AH_SagebrushCover_pct     | 0.55  |      0.784 |   8.141 |     12.135 |      4650 |     4583 |
| blm_aim   | center+loc | cover_gap    | GapCover_101_plus_pct     | 0.604 |      0.782 |  16.609 |     26.392 |      4176 |     4142 |
| blm_aim   | center+loc | height       | Hgt_Woody_Avg_cm          | 0.462 |      0.644 |  53.453 |     72.87  |      4273 |     4223 |
| blm_aim   | center+loc | height       | Hgt_Shrub_Avg_cm          | 0.366 |      0.582 |  21.054 |     26.448 |      4103 |     4011 |
| blm_aim   | center+loc | height       | Hgt_Herbaceous_Avg_cm     | 0.426 |      0.653 |   9.328 |     12.318 |      4563 |     4497 |
| blm_aim   | center+loc | richness     | NumSpp_Total_n            | 0.368 |      0.627 |   6.231 |      7.837 |      4650 |     4583 |
| ofo_trees | center+loc | basal_area   | live_ba_m2ha              | 0.331 |      0.669 |  15.429 |     18.864 |        79 |       22 |
| ofo_trees | center+loc | basal_area   | snag_ba_m2ha              | 0.121 |      0.826 |   6.361 |      6.785 |        77 |       22 |
| ofo_trees | center+loc | basal_area   | conifer_ba_m2ha           | 0.366 |      0.816 |  17.932 |     22.528 |        79 |       22 |
| ofo_trees | center+loc | basal_area   | hardwood_ba_m2ha          | 0.377 |      0.787 |   8.857 |     11.22  |        79 |       22 |
| ofo_trees | center+loc | size_density | qmd_cm                    | 0.189 |      0.5   |  12.031 |     13.359 |        78 |       22 |
| ofo_trees | center+loc | size_density | large_tree_density_per_ha | 0.055 |      0.269 |  22.055 |     22.69  |        79 |       22 |
| ofo_trees | center+loc | size_density | live_tree_density_per_ha  | 0.131 |      0.42  | 101.912 |    109.35  |        79 |       22 |
| ofo_trees | center+loc | height       | top_height_m              | 0.423 |      0.752 |   4.581 |      6.031 |        73 |       22 |
