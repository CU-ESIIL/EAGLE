# naip_clay: linear probe results

Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is outside the imagery years and uses the nearest available year. `score` is the macro average over classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species (AUROC, AP) or per-target (R2) value.

## multiclass (score = bal_acc)

| task                |   score | f1 range (per class)   |   min_count | pooling   |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   bal_acc |   macro_f1 |   acc |   chance |   n_classes |
|:--------------------|--------:|:-----------------------|------------:|:----------|----------:|---------:|-----------------:|--------------------:|----------:|-----------:|------:|---------:|------------:|
| nlcd                |   0.469 | 0.07 - 0.77            |           1 | naip_r15m |       443 |      449 |                0 |               0.094 |     0.469 |      0.455 | 0.5   |    0.067 |          15 |
| lfrdb_ecosys        |   0.124 | 0.00 - 0.75            |           1 | naip_r50m |      3966 |     3711 |              350 |               0.448 |     0.124 |      0.105 | 0.221 |    0.01  |          96 |
| lfrdb_nvc_group     |   0.122 | 0.00 - 0.76            |           1 | naip_r50m |      3966 |     3710 |              350 |               0.448 |     0.122 |      0.097 | 0.194 |    0.01  |         100 |
| nps_vmi_macrogroup  |   0.253 | 0.00 - 0.87            |           1 | naip_r30m |      3441 |     2661 |                6 |               0.084 |     0.253 |      0.222 | 0.331 |    0.018 |          57 |
| nps_vmi_group       |   0.23  | 0.00 - 0.90            |           1 | naip_r30m |      3441 |     2661 |                6 |               0.084 |     0.23  |      0.184 | 0.27  |    0.01  |          96 |
| vegbench_formation  |   0.3   | 0.00 - 0.52            |           1 | naip_r50m |      6163 |     3277 |                0 |               0.186 |     0.3   |      0.275 | 0.435 |    0.062 |          16 |
| vegbench_division   |   0.293 | 0.00 - 0.54            |           1 | naip_r50m |      6163 |     3277 |                0 |               0.186 |     0.293 |      0.257 | 0.393 |    0.048 |          21 |
| vegbench_macrogroup |   0.249 | 0.00 - 0.52            |           1 | naip_r50m |      6163 |     3277 |                0 |               0.186 |     0.249 |      0.199 | 0.288 |    0.026 |          38 |
| vegbench_group      |   0.193 | 0.00 - 0.55            |           1 | naip_r50m |      6163 |     3277 |                0 |               0.186 |     0.193 |      0.15  | 0.216 |    0.014 |          73 |

## multilabel (score = mean_auroc)

| task                     |   score |   mean_ap | auroc range (per species)   | ap range (per species)   |   min_count | pooling    |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_auroc |   mean_prevalence |   n_species |
|:-------------------------|--------:|----------:|:----------------------------|:-------------------------|------------:|:-----------|----------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------:|
| butterflies_occurrence   |   0.725 |     0.341 | 0.18 - 1.00                 | 0.01 - 1.00              |           1 | naip_r50m  |       136 |      129 |                0 |               0     |        0.725 |             0.136 |         215 |
| snapshot_usa_occurrence  |   0.694 |     0.096 | 0.08 - 1.00                 | 0.00 - 0.88              |           1 | naip_r100m |      1595 |     1783 |               31 |               0.396 |        0.694 |             0.035 |         150 |
| satbird_winter_occupancy |   0.912 |     0.407 | 0.42 - 1.00                 | 0.00 - 0.96              |           1 | naip_r300m |     34327 |     6187 |                0 |               1     |        0.912 |             0.087 |         587 |
| bbs_occurrence           |   0.838 |     0.201 | 0.11 - 1.00                 | 0.00 - 1.00              |           1 | naip_r150m |      1377 |     1389 |               22 |               0.164 |        0.838 |             0.038 |         342 |

## regression (score = mean_r2)

| task      |   score |   r2__cover_gap |   r2__height |   r2__richness |   r2__basal_area |   r2__size_density | r2 range (per target)   |   min_count | pooling   |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|----------------:|-------------:|---------------:|-----------------:|-------------------:|:------------------------|------------:|:----------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| blm_aim   |     nan |           0.498 |        0.303 |           0.22 |          nan     |            nan     | 0.22 - 0.53             |         nan | naip_r50m |      4648 |     4583 |              680 |               0.356 |     0.39  |           0.619 |           8 |
| ofo_trees |     nan |         nan     |       -0.45  |         nan    |           -0.322 |             -0.001 | -0.99 - 0.27            |         nan | naip_r30m |        86 |       23 |                0 |               0.761 |    -0.218 |           0.372 |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling   | group        | target                    |     r2 |   spearman |    rmse |   test_std |   n_train |   n_test |
|:----------|:----------|:-------------|:--------------------------|-------:|-----------:|--------:|-----------:|----------:|---------:|
| blm_aim   | naip_r50m | cover_gap    | TotalFoliarCover_pct      |  0.506 |      0.705 |  15.921 |     22.651 |      4648 |     4583 |
| blm_aim   | naip_r50m | cover_gap    | AH_ShrubCover_pct         |  0.501 |      0.726 |   9.681 |     13.702 |      4648 |     4583 |
| blm_aim   | naip_r50m | cover_gap    | AH_SagebrushCover_pct     |  0.528 |      0.751 |   8.334 |     12.135 |      4648 |     4583 |
| blm_aim   | naip_r50m | cover_gap    | GapCover_101_plus_pct     |  0.457 |      0.677 |  19.448 |     26.392 |      4174 |     4142 |
| blm_aim   | naip_r50m | height       | Hgt_Woody_Avg_cm          |  0.401 |      0.535 |  56.384 |     72.87  |      4271 |     4223 |
| blm_aim   | naip_r50m | height       | Hgt_Shrub_Avg_cm          |  0.264 |      0.527 |  22.683 |     26.448 |      4102 |     4011 |
| blm_aim   | naip_r50m | height       | Hgt_Herbaceous_Avg_cm     |  0.245 |      0.519 |  10.704 |     12.318 |      4561 |     4497 |
| blm_aim   | naip_r50m | richness     | NumSpp_Total_n            |  0.22  |      0.517 |   6.923 |      7.837 |      4648 |     4583 |
| ofo_trees | naip_r30m | basal_area   | live_ba_m2ha              | -0.268 |      0.162 |  21.244 |     18.864 |        79 |       22 |
| ofo_trees | naip_r30m | basal_area   | snag_ba_m2ha              | -0.992 |     -0.01  |   9.576 |      6.785 |        77 |       22 |
| ofo_trees | naip_r30m | basal_area   | conifer_ba_m2ha           | -0.027 |      0.19  |  22.828 |     22.528 |        79 |       22 |
| ofo_trees | naip_r30m | basal_area   | hardwood_ba_m2ha          | -0.001 |      0.659 |  11.227 |     11.22  |        79 |       22 |
| ofo_trees | naip_r30m | size_density | qmd_cm                    |  0.272 |      0.606 |  11.402 |     13.359 |        78 |       22 |
| ofo_trees | naip_r30m | size_density | large_tree_density_per_ha |  0.06  |      0.637 |  22.001 |     22.69  |        79 |       22 |
| ofo_trees | naip_r30m | size_density | live_tree_density_per_ha  | -0.336 |      0.354 | 126.376 |    109.35  |        79 |       22 |
| ofo_trees | naip_r30m | height       | top_height_m              | -0.45  |      0.377 |   7.263 |      6.031 |        73 |       22 |
