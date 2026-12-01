# lidr_std+loc: linear probe results

Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is outside the imagery years and uses the nearest available year. `score` is the macro average over classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species (AUROC, AP) or per-target (R2) value.

## multiclass (score = bal_acc)

| task                |   score | f1 range (per class)   |   min_count | pooling         |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   bal_acc |   macro_f1 |   acc |   chance |   n_classes |
|:--------------------|--------:|:-----------------------|------------:|:----------------|----------:|---------:|-----------------:|--------------------:|----------:|-----------:|------:|---------:|------------:|
| nlcd                |   0.26  | 0.00 - 0.53            |           1 | cookie_r15m+loc |       414 |      421 |               57 |               0.187 |     0.26  |      0.263 | 0.319 |    0.067 |          15 |
| lfrdb_ecosys        |   0.154 | 0.00 - 0.75            |           1 | cookie_r50m+loc |      3752 |     3558 |              717 |               0.996 |     0.154 |      0.113 | 0.136 |    0.009 |         109 |
| lfrdb_nvc_group     |   0.166 | 0.00 - 1.00            |           1 | cookie_r50m+loc |      3752 |     3557 |              717 |               0.996 |     0.166 |      0.112 | 0.14  |    0.009 |         111 |
| nps_vmi_macrogroup  |   0.24  | 0.00 - 0.94            |           1 | cookie_r30m+loc |      3334 |     2425 |              349 |               0.624 |     0.24  |      0.199 | 0.33  |    0.018 |          55 |
| nps_vmi_group       |   0.211 | 0.00 - 0.94            |           1 | cookie_r30m+loc |      3334 |     2425 |              349 |               0.624 |     0.211 |      0.161 | 0.237 |    0.011 |          94 |
| vegbench_formation  |   0.235 | 0.00 - 0.51            |           1 | cookie_r50m+loc |      5843 |     3106 |              491 |               0.472 |     0.235 |      0.169 | 0.257 |    0.062 |          16 |
| vegbench_division   |   0.221 | 0.00 - 0.49            |           1 | cookie_r50m+loc |      5843 |     3106 |              491 |               0.472 |     0.221 |      0.169 | 0.234 |    0.048 |          21 |
| vegbench_macrogroup |   0.21  | 0.00 - 0.52            |           1 | cookie_r50m+loc |      5843 |     3106 |              491 |               0.472 |     0.21  |      0.138 | 0.153 |    0.026 |          38 |
| vegbench_group      |   0.169 | 0.00 - 0.55            |           1 | cookie_r50m+loc |      5843 |     3106 |              491 |               0.472 |     0.169 |      0.096 | 0.132 |    0.014 |          72 |

## multilabel (score = mean_auroc)

| task                     |   score |   mean_ap | auroc range (per species)   | ap range (per species)   |   min_count | pooling          |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_auroc |   mean_prevalence |   n_species |
|:-------------------------|--------:|----------:|:----------------------------|:-------------------------|------------:|:-----------------|----------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------:|
| butterflies_occurrence   |   0.75  |     0.372 | 0.06 - 1.00                 | 0.01 - 1.00              |           1 | cookie_r50m+loc  |       135 |      129 |                1 |               0.343 |        0.75  |             0.136 |         214 |
| snapshot_usa_occurrence  |   0.761 |     0.125 | 0.03 - 1.00                 | 0.00 - 0.86              |           1 | cookie_r100m+loc |      1568 |     1721 |              120 |               0     |        0.761 |             0.035 |         148 |
| satbird_winter_occupancy |   0.907 |     0.394 | 0.13 - 1.00                 | 0.00 - 1.00              |           1 | cookie_r100m+loc |     32887 |     5883 |             1744 |               0     |        0.907 |             0.087 |         584 |
| bbs_occurrence           |   0.869 |     0.222 | 0.05 - 1.00                 | 0.00 - 1.00              |           1 | cookie_r100m+loc |      1386 |     1402 |                0 |               0.17  |        0.869 |             0.037 |         346 |

## regression (score = mean_r2)

| task      |   score |   r2__cover_gap |   r2__height |   r2__richness |   r2__basal_area |   r2__size_density | r2 range (per target)   |   min_count | pooling           |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|----------------:|-------------:|---------------:|-----------------:|-------------------:|:------------------------|------------:|:------------------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| blm_aim   |     nan |           0.306 |        0.336 |          0.196 |           nan    |            nan     | 0.20 - 0.56             |         nan | cookie_r22.9m+loc |      4511 |     4456 |              944 |               0.094 |     0.303 |           0.541 |           8 |
| ofo_trees |     nan |         nan     |        0.604 |        nan     |            -0.11 |              0.454 | -1.09 - 0.76            |         nan | cookie_r30m+loc   |        82 |       23 |                4 |               0     |     0.191 |           0.497 |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling           | group        | target                    |     r2 |   spearman |    rmse |   test_std |   n_train |   n_test |
|:----------|:------------------|:-------------|:--------------------------|-------:|-----------:|--------:|-----------:|----------:|---------:|
| blm_aim   | cookie_r22.9m+loc | cover_gap    | TotalFoliarCover_pct      |  0.381 |      0.605 |  17.837 |     22.668 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m+loc | cover_gap    | AH_ShrubCover_pct         |  0.214 |      0.492 |  12.096 |     13.645 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m+loc | cover_gap    | AH_SagebrushCover_pct     |  0.266 |      0.575 |  10.438 |     12.181 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m+loc | cover_gap    | GapCover_101_plus_pct     |  0.362 |      0.588 |  21.092 |     26.399 |      4057 |     4026 |
| blm_aim   | cookie_r22.9m+loc | height       | Hgt_Woody_Avg_cm          |  0.563 |      0.646 |  48.109 |     72.772 |      4139 |     4112 |
| blm_aim   | cookie_r22.9m+loc | height       | Hgt_Shrub_Avg_cm          |  0.226 |      0.499 |  22.857 |     25.975 |      3976 |     3910 |
| blm_aim   | cookie_r22.9m+loc | height       | Hgt_Herbaceous_Avg_cm     |  0.22  |      0.456 |  10.906 |     12.347 |      4426 |     4371 |
| blm_aim   | cookie_r22.9m+loc | richness     | NumSpp_Total_n            |  0.196 |      0.465 |   7.008 |      7.814 |      4511 |     4456 |
| ofo_trees | cookie_r30m+loc   | basal_area   | live_ba_m2ha              |  0.053 |      0.499 |  18.358 |     18.864 |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | basal_area   | snag_ba_m2ha              | -1.094 |     -0.261 |   9.82  |      6.785 |        73 |       22 |
| ofo_trees | cookie_r30m+loc   | basal_area   | conifer_ba_m2ha           |  0.061 |      0.356 |  21.835 |     22.528 |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | basal_area   | hardwood_ba_m2ha          |  0.542 |      0.618 |   7.597 |     11.22  |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | size_density | qmd_cm                    |  0.762 |      0.833 |   6.512 |     13.359 |        74 |       22 |
| ofo_trees | cookie_r30m+loc   | size_density | large_tree_density_per_ha |  0.667 |      0.611 |  13.097 |     22.69  |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | size_density | live_tree_density_per_ha  | -0.069 |      0.605 | 113.043 |    109.35  |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | height       | top_height_m              |  0.604 |      0.72  |   3.793 |      6.031 |        72 |       22 |
