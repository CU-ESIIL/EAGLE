# lidr_std_terrain: linear probe results

Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is outside the imagery years and uses the nearest available year. `score` is the macro average over classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species (AUROC, AP) or per-target (R2) value.

## multiclass (score = bal_acc)

| task                |   score | f1 range (per class)   |   min_count | pooling     |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   bal_acc |   macro_f1 |   acc |   chance |   n_classes |
|:--------------------|--------:|:-----------------------|------------:|:------------|----------:|---------:|-----------------:|--------------------:|----------:|-----------:|------:|---------:|------------:|
| nlcd                |   0.332 | 0.07 - 0.55            |           1 | cookie_r15m |       414 |      421 |               57 |               0.187 |     0.332 |      0.309 | 0.348 |    0.067 |          15 |
| lfrdb_ecosys        |   0.102 | 0.00 - 0.46            |           1 | cookie_r50m |      3752 |     3558 |              717 |               0.996 |     0.102 |      0.053 | 0.069 |    0.009 |         109 |
| lfrdb_nvc_group     |   0.09  | 0.00 - 0.46            |           1 | cookie_r50m |      3752 |     3557 |              717 |               0.996 |     0.09  |      0.042 | 0.056 |    0.009 |         111 |
| nps_vmi_macrogroup  |   0.251 | 0.00 - 0.88            |           1 | cookie_r30m |      3334 |     2425 |              349 |               0.624 |     0.251 |      0.154 | 0.194 |    0.018 |          55 |
| nps_vmi_group       |   0.161 | 0.00 - 0.88            |           1 | cookie_r30m |      3334 |     2425 |              349 |               0.624 |     0.161 |      0.107 | 0.117 |    0.011 |          94 |
| vegbench_formation  |   0.185 | 0.00 - 0.41            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.185 |      0.146 | 0.219 |    0.062 |          16 |
| vegbench_division   |   0.209 | 0.00 - 0.41            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.209 |      0.148 | 0.206 |    0.048 |          21 |
| vegbench_macrogroup |   0.215 | 0.00 - 0.65            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.215 |      0.131 | 0.16  |    0.026 |          38 |
| vegbench_group      |   0.151 | 0.00 - 0.57            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.151 |      0.085 | 0.113 |    0.014 |          72 |

## multilabel (score = mean_auroc)

| task                     |   score |   mean_ap | auroc range (per species)   | ap range (per species)   |   min_count | pooling      |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_auroc |   mean_prevalence |   n_species |
|:-------------------------|--------:|----------:|:----------------------------|:-------------------------|------------:|:-------------|----------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------:|
| butterflies_occurrence   |   0.585 |     0.212 | 0.02 - 0.99                 | 0.01 - 0.88              |           1 | cookie_r50m  |       135 |      129 |                1 |               0.343 |        0.585 |             0.136 |         214 |
| snapshot_usa_occurrence  |   0.725 |     0.098 | 0.06 - 1.00                 | 0.00 - 0.89              |           1 | cookie_r100m |      1568 |     1721 |              120 |               0     |        0.725 |             0.035 |         148 |
| satbird_winter_occupancy |   0.808 |     0.203 | 0.21 - 1.00                 | 0.00 - 0.89              |           1 | cookie_r100m |     32887 |     5883 |             1744 |               0     |        0.808 |             0.087 |         584 |
| bbs_occurrence           |   0.762 |     0.108 | 0.02 - 1.00                 | 0.00 - 0.87              |           1 | cookie_r100m |      1386 |     1402 |                0 |               0.17  |        0.762 |             0.037 |         346 |

## regression (score = mean_r2)

| task      |   score |   r2__cover_gap |   r2__height |   r2__richness |   r2__basal_area |   r2__size_density | r2 range (per target)   |   min_count | pooling       |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|----------------:|-------------:|---------------:|-----------------:|-------------------:|:------------------------|------------:|:--------------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| blm_aim   |     nan |           0.185 |        0.267 |          0.139 |          nan     |            nan     | 0.07 - 0.56             |         nan | cookie_r22.9m |      4511 |     4456 |              944 |               0.094 |      0.21 |           0.435 |           8 |
| ofo_trees |     nan |         nan     |        0.77  |        nan     |            0.641 |              0.515 | 0.25 - 0.81             |         nan | cookie_r30m   |        82 |       23 |                4 |               0     |      0.61 |           0.766 |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling       | group        | target                    |    r2 |   spearman |   rmse |   test_std |   n_train |   n_test |
|:----------|:--------------|:-------------|:--------------------------|------:|-----------:|-------:|-----------:|----------:|---------:|
| blm_aim   | cookie_r22.9m | cover_gap    | TotalFoliarCover_pct      | 0.125 |      0.356 | 21.209 |     22.668 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m | cover_gap    | AH_ShrubCover_pct         | 0.192 |      0.476 | 12.266 |     13.645 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m | cover_gap    | AH_SagebrushCover_pct     | 0.246 |      0.557 | 10.578 |     12.181 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m | cover_gap    | GapCover_101_plus_pct     | 0.18  |      0.357 | 23.911 |     26.399 |      4057 |     4026 |
| blm_aim   | cookie_r22.9m | height       | Hgt_Woody_Avg_cm          | 0.558 |      0.614 | 48.403 |     72.772 |      4139 |     4112 |
| blm_aim   | cookie_r22.9m | height       | Hgt_Shrub_Avg_cm          | 0.175 |      0.45  | 23.597 |     25.975 |      3976 |     3910 |
| blm_aim   | cookie_r22.9m | height       | Hgt_Herbaceous_Avg_cm     | 0.068 |      0.278 | 11.921 |     12.347 |      4426 |     4371 |
| blm_aim   | cookie_r22.9m | richness     | NumSpp_Total_n            | 0.139 |      0.396 |  7.249 |      7.814 |      4511 |     4456 |
| ofo_trees | cookie_r30m   | basal_area   | live_ba_m2ha              | 0.772 |      0.857 |  9.01  |     18.864 |        75 |       22 |
| ofo_trees | cookie_r30m   | basal_area   | snag_ba_m2ha              | 0.253 |      0.584 |  5.863 |      6.785 |        73 |       22 |
| ofo_trees | cookie_r30m   | basal_area   | conifer_ba_m2ha           | 0.81  |      0.92  |  9.821 |     22.528 |        75 |       22 |
| ofo_trees | cookie_r30m   | basal_area   | hardwood_ba_m2ha          | 0.728 |      0.638 |  5.848 |     11.22  |        75 |       22 |
| ofo_trees | cookie_r30m   | size_density | qmd_cm                    | 0.64  |      0.82  |  8.011 |     13.359 |        74 |       22 |
| ofo_trees | cookie_r30m   | size_density | large_tree_density_per_ha | 0.489 |      0.68  | 16.218 |     22.69  |        75 |       22 |
| ofo_trees | cookie_r30m   | size_density | live_tree_density_per_ha  | 0.415 |      0.732 | 83.659 |    109.35  |        75 |       22 |
| ofo_trees | cookie_r30m   | height       | top_height_m              | 0.77  |      0.896 |  2.889 |      6.031 |        72 |       22 |
