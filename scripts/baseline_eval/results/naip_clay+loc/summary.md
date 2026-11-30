# naip_clay+loc: linear probe results

Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is outside the imagery years and uses the nearest available year. `score` is the macro average over classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species (AUROC, AP) or per-target (R2) value.

## multiclass (score = bal_acc)

| task                |   score | f1 range (per class)   |   min_count | pooling       |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   bal_acc |   macro_f1 |   acc |   chance |   n_classes |
|:--------------------|--------:|:-----------------------|------------:|:--------------|----------:|---------:|-----------------:|--------------------:|----------:|-----------:|------:|---------:|------------:|
| nlcd                |   0.629 | 0.40 - 0.73            |          20 | naip_r15m+loc |       443 |      449 |                0 |               0.094 |     0.629 |      0.628 | 0.641 |    0.125 |           8 |
| nlcd                |   0.496 | 0.16 - 0.71            |           1 | naip_r15m+loc |       443 |      449 |                0 |               0.094 |     0.496 |      0.473 | 0.511 |    0.067 |          15 |
| lfrdb_ecosys        |   0.405 | 0.00 - 0.89            |          20 | naip_r50m+loc |      3966 |     3711 |              350 |               0.448 |     0.405 |      0.37  | 0.499 |    0.045 |          22 |
| lfrdb_ecosys        |   0.141 | 0.00 - 0.59            |           1 | naip_r50m+loc |      3966 |     3711 |              350 |               0.448 |     0.141 |      0.109 | 0.246 |    0.01  |          96 |
| lfrdb_nvc_group     |   0.298 | 0.00 - 0.88            |          20 | naip_r50m+loc |      3966 |     3710 |              350 |               0.448 |     0.298 |      0.265 | 0.358 |    0.037 |          27 |
| lfrdb_nvc_group     |   0.138 | 0.00 - 0.80            |           1 | naip_r50m+loc |      3966 |     3710 |              350 |               0.448 |     0.138 |      0.101 | 0.227 |    0.01  |         100 |
| nps_vmi_macrogroup  |   0.381 | 0.00 - 0.95            |          20 | naip_r30m+loc |      3441 |     2661 |                6 |               0.084 |     0.381 |      0.369 | 0.449 |    0.042 |          24 |
| nps_vmi_macrogroup  |   0.287 | 0.00 - 0.88            |           1 | naip_r30m+loc |      3441 |     2661 |                6 |               0.084 |     0.287 |      0.243 | 0.359 |    0.018 |          57 |
| nps_vmi_group       |   0.406 | 0.00 - 0.98            |          20 | naip_r30m+loc |      3441 |     2661 |                6 |               0.084 |     0.406 |      0.394 | 0.477 |    0.043 |          23 |
| nps_vmi_group       |   0.2   | 0.00 - 0.94            |           1 | naip_r30m+loc |      3441 |     2661 |                6 |               0.084 |     0.2   |      0.174 | 0.291 |    0.01  |          96 |
| vegbench_formation  |   0.43  | 0.21 - 0.55            |          20 | naip_r50m+loc |      6163 |     3277 |                0 |               0.186 |     0.43  |      0.409 | 0.459 |    0.091 |          11 |
| vegbench_formation  |   0.326 | 0.00 - 0.55            |           1 | naip_r50m+loc |      6163 |     3277 |                0 |               0.186 |     0.326 |      0.284 | 0.421 |    0.062 |          16 |
| vegbench_division   |   0.416 | 0.08 - 0.57            |          20 | naip_r50m+loc |      6163 |     3277 |                0 |               0.186 |     0.416 |      0.359 | 0.413 |    0.062 |          16 |
| vegbench_division   |   0.291 | 0.00 - 0.54            |           1 | naip_r50m+loc |      6163 |     3277 |                0 |               0.186 |     0.291 |      0.216 | 0.279 |    0.048 |          21 |
| vegbench_macrogroup |   0.355 | 0.05 - 0.60            |          20 | naip_r50m+loc |      6163 |     3277 |                0 |               0.186 |     0.355 |      0.29  | 0.335 |    0.037 |          27 |
| vegbench_macrogroup |   0.273 | 0.00 - 0.48            |           1 | naip_r50m+loc |      6163 |     3277 |                0 |               0.186 |     0.273 |      0.176 | 0.2   |    0.026 |          38 |
| vegbench_group      |   0.262 | 0.00 - 0.59            |          20 | naip_r50m+loc |      6163 |     3277 |                0 |               0.186 |     0.262 |      0.236 | 0.273 |    0.024 |          41 |
| vegbench_group      |   0.196 | 0.00 - 0.53            |           1 | naip_r50m+loc |      6163 |     3277 |                0 |               0.186 |     0.196 |      0.148 | 0.221 |    0.014 |          73 |

## multilabel (score = mean_auroc)

| task                     |   score |   mean_ap | auroc range (per species)   | ap range (per species)   |   min_count | pooling        |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_auroc |   mean_prevalence |   n_species |
|:-------------------------|--------:|----------:|:----------------------------|:-------------------------|------------:|:---------------|----------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------:|
| bbs_occurrence           |   0.897 |     0.241 | 0.66 - 0.99                 | 0.01 - 0.87              |          20 | naip_r150m+loc |      6412 |     6421 |              101 |               0.227 |        0.897 |             0.037 |         163 |
| bbs_occurrence           |   0.906 |     0.164 | 0.11 - 1.00                 | 0.00 - 1.00              |           1 | naip_r150m+loc |      6412 |     6421 |              101 |               0.227 |        0.906 |             0.018 |         353 |
| butterflies_occurrence   |   0.735 |     0.633 | 0.58 - 0.96                 | 0.21 - 0.94              |          20 | naip_r50m+loc  |       136 |      129 |                0 |               0     |        0.735 |             0.408 |          51 |
| butterflies_occurrence   |   0.815 |     0.476 | 0.20 - 1.00                 | 0.01 - 1.00              |           1 | naip_r50m+loc  |       136 |      129 |                0 |               0     |        0.815 |             0.136 |         215 |
| snapshot_usa_occurrence  |   0.794 |     0.325 | 0.44 - 0.99                 | 0.02 - 0.93              |          20 | naip_r100m+loc |      1595 |     1783 |               31 |               0.396 |        0.794 |             0.128 |          37 |
| snapshot_usa_occurrence  |   0.78  |     0.148 | 0.16 - 1.00                 | 0.00 - 1.00              |           1 | naip_r100m+loc |      1595 |     1783 |               31 |               0.396 |        0.78  |             0.035 |         150 |
| satbird_winter_occupancy |   0.936 |     0.563 | 0.64 - 1.00                 | 0.03 - 0.96              |          20 | naip_r300m+loc |     34327 |     6187 |                0 |               1     |        0.936 |             0.109 |         467 |
| satbird_winter_occupancy |   0.934 |     0.479 | 0.14 - 1.00                 | 0.00 - 1.00              |           1 | naip_r300m+loc |     34327 |     6187 |                0 |               1     |        0.934 |             0.087 |         587 |

## regression (score = mean_r2)

| task      |   score |   r2__cover_gap |   r2__height |   r2__richness |   r2__basal_area |   r2__size_density | r2 range (per target)   |   min_count | pooling       |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|----------------:|-------------:|---------------:|-----------------:|-------------------:|:------------------------|------------:|:--------------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| blm_aim   |     nan |           0.546 |        0.389 |          0.342 |          nan     |            nan     | 0.34 - 0.58             |         nan | naip_r50m+loc |      4648 |     4583 |              680 |               0.356 |     0.462 |           0.682 |           8 |
| ofo_trees |     nan |         nan     |        0.089 |        nan     |            0.067 |              0.031 | -0.10 - 0.26            |         nan | naip_r30m+loc |        86 |       23 |                0 |               0.761 |     0.056 |           0.316 |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling       | group        | target                    |     r2 |   spearman |    rmse |   test_std |   n_train |   n_test |
|:----------|:--------------|:-------------|:--------------------------|-------:|-----------:|--------:|-----------:|----------:|---------:|
| blm_aim   | naip_r50m+loc | cover_gap    | TotalFoliarCover_pct      |  0.584 |      0.75  |  14.61  |     22.651 |      4648 |     4583 |
| blm_aim   | naip_r50m+loc | cover_gap    | AH_ShrubCover_pct         |  0.521 |      0.745 |   9.487 |     13.702 |      4648 |     4583 |
| blm_aim   | naip_r50m+loc | cover_gap    | AH_SagebrushCover_pct     |  0.552 |      0.779 |   8.124 |     12.135 |      4648 |     4583 |
| blm_aim   | naip_r50m+loc | cover_gap    | GapCover_101_plus_pct     |  0.527 |      0.729 |  18.153 |     26.392 |      4174 |     4142 |
| blm_aim   | naip_r50m+loc | height       | Hgt_Woody_Avg_cm          |  0.459 |      0.65  |  53.596 |     72.87  |      4271 |     4223 |
| blm_aim   | naip_r50m+loc | height       | Hgt_Shrub_Avg_cm          |  0.358 |      0.61  |  21.187 |     26.448 |      4102 |     4011 |
| blm_aim   | naip_r50m+loc | height       | Hgt_Herbaceous_Avg_cm     |  0.35  |      0.585 |   9.928 |     12.318 |      4561 |     4497 |
| blm_aim   | naip_r50m+loc | richness     | NumSpp_Total_n            |  0.342 |      0.606 |   6.358 |      7.837 |      4648 |     4583 |
| ofo_trees | naip_r30m+loc | basal_area   | live_ba_m2ha              | -0.049 |      0.142 |  19.324 |     18.864 |        79 |       22 |
| ofo_trees | naip_r30m+loc | basal_area   | snag_ba_m2ha              | -0.1   |      0.168 |   7.116 |      6.785 |        77 |       22 |
| ofo_trees | naip_r30m+loc | basal_area   | conifer_ba_m2ha           |  0.158 |      0.365 |  20.677 |     22.528 |        79 |       22 |
| ofo_trees | naip_r30m+loc | basal_area   | hardwood_ba_m2ha          |  0.261 |      0.793 |   9.645 |     11.22  |        79 |       22 |
| ofo_trees | naip_r30m+loc | size_density | qmd_cm                    |  0.161 |      0.267 |  12.237 |     13.359 |        78 |       22 |
| ofo_trees | naip_r30m+loc | size_density | large_tree_density_per_ha | -0.011 |      0.228 |  22.819 |     22.69  |        79 |       22 |
| ofo_trees | naip_r30m+loc | size_density | live_tree_density_per_ha  | -0.057 |      0.095 | 112.408 |    109.35  |        79 |       22 |
| ofo_trees | naip_r30m+loc | height       | top_height_m              |  0.089 |      0.47  |   5.756 |      6.031 |        73 |       22 |
