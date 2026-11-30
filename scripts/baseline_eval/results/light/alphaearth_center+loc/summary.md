# alphaearth_center+loc: linear probe results

Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is outside the imagery years and uses the nearest available year. `score` is the macro average over classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species (AUROC, AP) or per-target (R2) value.

## multiclass (score = bal_acc)

| task                |   score | f1 range (per class)   |   min_count | pooling    |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   bal_acc |   macro_f1 |   acc |   chance |   n_classes |
|:--------------------|--------:|:-----------------------|------------:|:-----------|----------:|---------:|-----------------:|--------------------:|----------:|-----------:|------:|---------:|------------:|
| nlcd                |   0.544 | 0.24 - 0.79            |           1 | center+loc |       443 |      449 |                0 |               0.187 |     0.544 |      0.538 | 0.578 |    0.067 |          15 |
| lfrdb_ecosys        |   0.263 | 0.00 - 1.00            |           1 | center+loc |      4041 |     3986 |                0 |               0.996 |     0.263 |      0.2   | 0.289 |    0.009 |         112 |
| lfrdb_nvc_group     |   0.212 | 0.00 - 0.82            |           1 | center+loc |      4041 |     3985 |                0 |               0.996 |     0.212 |      0.154 | 0.246 |    0.009 |         114 |
| nps_vmi_macrogroup  |   0.343 | 0.00 - 0.93            |           1 | center+loc |      3441 |     2667 |                0 |               0.624 |     0.343 |      0.302 | 0.423 |    0.018 |          57 |
| nps_vmi_group       |   0.29  | 0.00 - 0.97            |           1 | center+loc |      3441 |     2667 |                0 |               0.624 |     0.29  |      0.24  | 0.347 |    0.01  |          96 |
| vegbench_formation  |   0.382 | 0.00 - 0.60            |           1 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.382 |      0.333 | 0.503 |    0.062 |          16 |
| vegbench_division   |   0.387 | 0.00 - 0.61            |           1 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.387 |      0.331 | 0.458 |    0.048 |          21 |
| vegbench_macrogroup |   0.322 | 0.00 - 0.59            |           1 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.322 |      0.263 | 0.351 |    0.026 |          38 |
| vegbench_group      |   0.272 | 0.00 - 0.66            |           1 | center+loc |      6163 |     3277 |                0 |               0.472 |     0.272 |      0.194 | 0.286 |    0.014 |          73 |

## multilabel (score = mean_auroc)

| task                     |   score |   mean_ap | auroc range (per species)   | ap range (per species)   |   min_count | pooling    |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_auroc |   mean_prevalence |   n_species |
|:-------------------------|--------:|----------:|:----------------------------|:-------------------------|------------:|:-----------|----------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------:|
| bbs_occurrence           |   0.898 |     0.157 | 0.48 - 1.00                 | 0.00 - 0.92              |           1 | center+loc |      6450 |     6484 |                0 |               0.215 |        0.898 |             0.017 |         358 |
| butterflies_occurrence   |   0.774 |     0.44  | 0.02 - 1.00                 | 0.01 - 1.00              |           1 | center+loc |       136 |      129 |                0 |               0.343 |        0.774 |             0.136 |         215 |
| snapshot_usa_occurrence  |   0.755 |     0.139 | 0.01 - 1.00                 | 0.00 - 1.00              |           1 | center+loc |      1595 |     1814 |                0 |               0     |        0.755 |             0.035 |         150 |
| satbird_winter_occupancy |   0.93  |     0.465 | 0.16 - 1.00                 | 0.00 - 1.00              |           1 | center+loc |     34327 |     6187 |                0 |               0     |        0.93  |             0.087 |         587 |

## regression (score = mean_r2)

| task      |   score |   r2__cover_gap |   r2__height |   r2__richness |   r2__basal_area |   r2__size_density | r2 range (per target)   |   min_count | pooling    |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|----------------:|-------------:|---------------:|-----------------:|-------------------:|:------------------------|------------:|:-----------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| blm_aim   |     nan |           0.599 |        0.415 |          0.368 |          nan     |            nan     | 0.35 - 0.68             |         nan | center+loc |      4650 |     4583 |              678 |               0.094 |     0.501 |           0.702 |           8 |
| ofo_trees |     nan |         nan     |       -0.693 |        nan     |           -0.211 |             -0.124 | -1.27 - 0.55            |         nan | center+loc |        86 |       23 |                0 |               0     |    -0.239 |           0.338 |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling    | group        | target                    |     r2 |   spearman |    rmse |   test_std |   n_train |   n_test |
|:----------|:-----------|:-------------|:--------------------------|-------:|-----------:|--------:|-----------:|----------:|---------:|
| blm_aim   | center+loc | cover_gap    | TotalFoliarCover_pct      |  0.679 |      0.817 |  12.835 |     22.651 |      4650 |     4583 |
| blm_aim   | center+loc | cover_gap    | AH_ShrubCover_pct         |  0.56  |      0.76  |   9.093 |     13.702 |      4650 |     4583 |
| blm_aim   | center+loc | cover_gap    | AH_SagebrushCover_pct     |  0.55  |      0.781 |   8.14  |     12.135 |      4650 |     4583 |
| blm_aim   | center+loc | cover_gap    | GapCover_101_plus_pct     |  0.607 |      0.783 |  16.553 |     26.392 |      4176 |     4142 |
| blm_aim   | center+loc | height       | Hgt_Woody_Avg_cm          |  0.47  |      0.62  |  53.045 |     72.87  |      4273 |     4223 |
| blm_aim   | center+loc | height       | Hgt_Shrub_Avg_cm          |  0.353 |      0.572 |  21.266 |     26.448 |      4103 |     4011 |
| blm_aim   | center+loc | height       | Hgt_Herbaceous_Avg_cm     |  0.423 |      0.652 |   9.358 |     12.318 |      4563 |     4497 |
| blm_aim   | center+loc | richness     | NumSpp_Total_n            |  0.368 |      0.628 |   6.23  |      7.837 |      4650 |     4583 |
| ofo_trees | center+loc | basal_area   | live_ba_m2ha              | -0.191 |      0.186 |  20.585 |     18.864 |        79 |       22 |
| ofo_trees | center+loc | basal_area   | snag_ba_m2ha              | -1.268 |     -0.321 |  10.219 |      6.785 |        77 |       22 |
| ofo_trees | center+loc | basal_area   | conifer_ba_m2ha           |  0.07  |      0.383 |  21.72  |     22.528 |        79 |       22 |
| ofo_trees | center+loc | basal_area   | hardwood_ba_m2ha          |  0.546 |      0.78  |   7.56  |     11.22  |        79 |       22 |
| ofo_trees | center+loc | size_density | qmd_cm                    |  0.115 |      0.447 |  12.568 |     13.359 |        78 |       22 |
| ofo_trees | center+loc | size_density | large_tree_density_per_ha | -0.237 |      0.462 |  25.239 |     22.69  |        79 |       22 |
| ofo_trees | center+loc | size_density | live_tree_density_per_ha  | -0.251 |      0.276 | 122.286 |    109.35  |        79 |       22 |
| ofo_trees | center+loc | height       | top_height_m              | -0.693 |      0.493 |   7.846 |      6.031 |        73 |       22 |
