# forpt+loc: linear probe results

Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is outside the imagery years and uses the nearest available year. `score` is the macro average over classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species (AUROC, AP) or per-target (R2) value.

## multiclass (score = bal_acc)

| task                |   score | f1 range (per class)   |   min_count | pooling         |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   bal_acc |   macro_f1 |   acc |   chance |   n_classes |
|:--------------------|--------:|:-----------------------|------------:|:----------------|----------:|---------:|-----------------:|--------------------:|----------:|-----------:|------:|---------:|------------:|
| nlcd                |   0.283 | 0.00 - 0.58            |           1 | cookie_r15m+loc |       414 |      421 |               57 |               0.187 |     0.283 |      0.289 | 0.348 |    0.067 |          15 |
| lfrdb_ecosys        |   0.167 | 0.00 - 1.00            |           1 | cookie_r50m+loc |      3752 |     3558 |              717 |               0.996 |     0.167 |      0.136 | 0.182 |    0.009 |         109 |
| lfrdb_nvc_group     |   0.152 | 0.00 - 0.67            |           1 | cookie_r50m+loc |      3752 |     3557 |              717 |               0.996 |     0.152 |      0.119 | 0.182 |    0.009 |         111 |
| nps_vmi_macrogroup  |   0.277 | 0.00 - 0.91            |           1 | cookie_r30m+loc |      3334 |     2425 |              349 |               0.624 |     0.277 |      0.243 | 0.38  |    0.018 |          55 |
| nps_vmi_group       |   0.216 | 0.00 - 0.91            |           1 | cookie_r30m+loc |      3334 |     2425 |              349 |               0.624 |     0.216 |      0.172 | 0.306 |    0.011 |          94 |
| vegbench_formation  |   0.275 | 0.00 - 0.58            |           1 | cookie_r50m+loc |      5843 |     3106 |              491 |               0.472 |     0.275 |      0.251 | 0.432 |    0.062 |          16 |
| vegbench_division   |   0.275 | 0.00 - 0.56            |           1 | cookie_r50m+loc |      5843 |     3106 |              491 |               0.472 |     0.275 |      0.245 | 0.412 |    0.048 |          21 |
| vegbench_macrogroup |   0.25  | 0.00 - 0.53            |           1 | cookie_r50m+loc |      5843 |     3106 |              491 |               0.472 |     0.25  |      0.195 | 0.281 |    0.026 |          38 |
| vegbench_group      |   0.205 | 0.00 - 0.56            |           1 | cookie_r50m+loc |      5843 |     3106 |              491 |               0.472 |     0.205 |      0.155 | 0.224 |    0.014 |          72 |

## multilabel (score = mean_auroc)

| task                     |   score |   mean_ap | auroc range (per species)   | ap range (per species)   |   min_count | pooling          |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_auroc |   mean_prevalence |   n_species |
|:-------------------------|--------:|----------:|:----------------------------|:-------------------------|------------:|:-----------------|----------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------:|
| butterflies_occurrence   |   0.736 |     0.379 | 0.00 - 1.00                 | 0.01 - 1.00              |           1 | cookie_r50m+loc  |       135 |      129 |                1 |               0.343 |        0.736 |             0.136 |         214 |
| snapshot_usa_occurrence  |   0.692 |     0.118 | 0.00 - 1.00                 | 0.00 - 1.00              |           1 | cookie_r100m+loc |      1568 |     1721 |              120 |               0     |        0.692 |             0.035 |         148 |
| satbird_winter_occupancy |   0.906 |     0.406 | 0.22 - 1.00                 | 0.00 - 1.00              |           1 | cookie_r100m+loc |     32887 |     5883 |             1744 |               0     |        0.906 |             0.087 |         584 |
| bbs_occurrence           |   0.852 |     0.215 | 0.13 - 1.00                 | 0.00 - 1.00              |           1 | cookie_r100m+loc |      1386 |     1402 |                0 |               0.17  |        0.852 |             0.037 |         346 |

## regression (score = mean_r2)

| task      |   score |   r2__cover_gap |   r2__height |   r2__richness |   r2__basal_area |   r2__size_density | r2 range (per target)   |   min_count | pooling           |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|----------------:|-------------:|---------------:|-----------------:|-------------------:|:------------------------|------------:|:------------------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| blm_aim   |     nan |           0.344 |        0.336 |          0.254 |           nan    |            nan     | 0.20 - 0.55             |         nan | cookie_r22.9m+loc |      4511 |     4456 |              944 |               0.094 |     0.33  |           0.566 |           8 |
| ofo_trees |     nan |         nan     |        0.498 |        nan     |             0.17 |              0.401 | -0.13 - 0.61            |         nan | cookie_r30m+loc   |        82 |       23 |                4 |               0     |     0.297 |           0.655 |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling           | group        | target                    |     r2 |   spearman |   rmse |   test_std |   n_train |   n_test |
|:----------|:------------------|:-------------|:--------------------------|-------:|-----------:|-------:|-----------:|----------:|---------:|
| blm_aim   | cookie_r22.9m+loc | cover_gap    | TotalFoliarCover_pct      |  0.398 |      0.621 | 17.594 |     22.668 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m+loc | cover_gap    | AH_ShrubCover_pct         |  0.292 |      0.57  | 11.481 |     13.645 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m+loc | cover_gap    | AH_SagebrushCover_pct     |  0.321 |      0.624 | 10.04  |     12.181 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m+loc | cover_gap    | GapCover_101_plus_pct     |  0.366 |      0.594 | 21.021 |     26.399 |      4057 |     4026 |
| blm_aim   | cookie_r22.9m+loc | height       | Hgt_Woody_Avg_cm          |  0.554 |      0.599 | 48.574 |     72.772 |      4139 |     4112 |
| blm_aim   | cookie_r22.9m+loc | height       | Hgt_Shrub_Avg_cm          |  0.252 |      0.522 | 22.464 |     25.975 |      3976 |     3910 |
| blm_aim   | cookie_r22.9m+loc | height       | Hgt_Herbaceous_Avg_cm     |  0.202 |      0.456 | 11.029 |     12.347 |      4426 |     4371 |
| blm_aim   | cookie_r22.9m+loc | richness     | NumSpp_Total_n            |  0.254 |      0.539 |  6.749 |      7.814 |      4511 |     4456 |
| ofo_trees | cookie_r30m+loc   | basal_area   | live_ba_m2ha              | -0.129 |      0.509 | 20.041 |     18.864 |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | basal_area   | snag_ba_m2ha              | -0.02  |      0.544 |  6.852 |      6.785 |        73 |       22 |
| ofo_trees | cookie_r30m+loc   | basal_area   | conifer_ba_m2ha           |  0.222 |      0.345 | 19.874 |     22.528 |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | basal_area   | hardwood_ba_m2ha          |  0.606 |      0.743 |  7.044 |     11.22  |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | size_density | qmd_cm                    |  0.515 |      0.824 |  9.305 |     13.359 |        74 |       22 |
| ofo_trees | cookie_r30m+loc   | size_density | large_tree_density_per_ha |  0.317 |      0.532 | 18.752 |     22.69  |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | size_density | live_tree_density_per_ha  |  0.37  |      0.831 | 86.792 |    109.35  |        75 |       22 |
| ofo_trees | cookie_r30m+loc   | height       | top_height_m              |  0.498 |      0.915 |  4.275 |      6.031 |        72 |       22 |
