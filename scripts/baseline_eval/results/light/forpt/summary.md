# forpt: linear probe results

Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is outside the imagery years and uses the nearest available year. `score` is the macro average over classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species (AUROC, AP) or per-target (R2) value.

## multiclass (score = bal_acc)

| task                |   score | f1 range (per class)   |   min_count | pooling     |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   bal_acc |   macro_f1 |   acc |   chance |   n_classes |
|:--------------------|--------:|:-----------------------|------------:|:------------|----------:|---------:|-----------------:|--------------------:|----------:|-----------:|------:|---------:|------------:|
| nlcd                |   0.233 | 0.00 - 0.54            |           1 | cookie_r15m |       414 |      421 |               57 |               0.187 |     0.233 |      0.244 | 0.283 |    0.067 |          15 |
| lfrdb_ecosys        |   0.106 | 0.00 - 0.67            |           1 | cookie_r50m |      3752 |     3558 |              717 |               0.996 |     0.106 |      0.078 | 0.127 |    0.009 |         109 |
| lfrdb_nvc_group     |   0.105 | 0.00 - 0.67            |           1 | cookie_r50m |      3752 |     3557 |              717 |               0.996 |     0.105 |      0.08  | 0.126 |    0.009 |         111 |
| nps_vmi_macrogroup  |   0.209 | 0.00 - 0.60            |           1 | cookie_r30m |      3334 |     2425 |              349 |               0.624 |     0.209 |      0.161 | 0.265 |    0.018 |          55 |
| nps_vmi_group       |   0.164 | 0.00 - 0.60            |           1 | cookie_r30m |      3334 |     2425 |              349 |               0.624 |     0.164 |      0.119 | 0.192 |    0.011 |          94 |
| vegbench_formation  |   0.239 | 0.00 - 0.58            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.239 |      0.218 | 0.374 |    0.062 |          16 |
| vegbench_division   |   0.257 | 0.00 - 0.58            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.257 |      0.212 | 0.326 |    0.048 |          21 |
| vegbench_macrogroup |   0.191 | 0.00 - 0.53            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.191 |      0.152 | 0.239 |    0.026 |          38 |
| vegbench_group      |   0.15  | 0.00 - 0.65            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.15  |      0.122 | 0.195 |    0.014 |          72 |

## multilabel (score = mean_auroc)

| task                     |   score |   mean_ap | auroc range (per species)   | ap range (per species)   |   min_count | pooling      |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_auroc |   mean_prevalence |   n_species |
|:-------------------------|--------:|----------:|:----------------------------|:-------------------------|------------:|:-------------|----------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------:|
| butterflies_occurrence   |   0.529 |     0.19  | 0.00 - 1.00                 | 0.01 - 1.00              |           1 | cookie_r50m  |       135 |      129 |                1 |               0.343 |        0.529 |             0.136 |         214 |
| snapshot_usa_occurrence  |   0.655 |     0.086 | 0.00 - 1.00                 | 0.00 - 0.91              |           1 | cookie_r100m |      1568 |     1721 |              120 |               0     |        0.655 |             0.035 |         148 |
| satbird_winter_occupancy |   0.791 |     0.207 | 0.20 - 1.00                 | 0.00 - 0.88              |           1 | cookie_r100m |     32887 |     5883 |             1744 |               0     |        0.791 |             0.087 |         584 |
| bbs_occurrence           |   0.698 |     0.096 | 0.01 - 1.00                 | 0.00 - 0.78              |           1 | cookie_r100m |      1386 |     1402 |                0 |               0.17  |        0.698 |             0.037 |         346 |

## regression (score = mean_r2)

| task      |   score |   r2__cover_gap |   r2__height |   r2__richness |   r2__basal_area |   r2__size_density | r2 range (per target)   |   min_count | pooling       |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|----------------:|-------------:|---------------:|-----------------:|-------------------:|:------------------------|------------:|:--------------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| blm_aim   |     nan |           0.118 |        0.249 |           0.17 |          nan     |            nan     | 0.02 - 0.55             |         nan | cookie_r22.9m |      4511 |     4456 |              944 |               0.094 |     0.173 |           0.391 |           8 |
| ofo_trees |     nan |         nan     |        0.349 |         nan    |            0.028 |              0.556 | -0.45 - 0.70            |         nan | cookie_r30m   |        82 |       23 |                4 |               0     |     0.266 |           0.668 |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling       | group        | target                    |     r2 |   spearman |   rmse |   test_std |   n_train |   n_test |
|:----------|:--------------|:-------------|:--------------------------|-------:|-----------:|-------:|-----------:|----------:|---------:|
| blm_aim   | cookie_r22.9m | cover_gap    | TotalFoliarCover_pct      |  0.086 |      0.302 | 21.666 |     22.668 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m | cover_gap    | AH_ShrubCover_pct         |  0.169 |      0.444 | 12.441 |     13.645 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m | cover_gap    | AH_SagebrushCover_pct     |  0.152 |      0.43  | 11.218 |     12.181 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m | cover_gap    | GapCover_101_plus_pct     |  0.063 |      0.285 | 25.551 |     26.399 |      4057 |     4026 |
| blm_aim   | cookie_r22.9m | height       | Hgt_Woody_Avg_cm          |  0.547 |      0.548 | 48.987 |     72.772 |      4139 |     4112 |
| blm_aim   | cookie_r22.9m | height       | Hgt_Shrub_Avg_cm          |  0.182 |      0.441 | 23.497 |     25.975 |      3976 |     3910 |
| blm_aim   | cookie_r22.9m | height       | Hgt_Herbaceous_Avg_cm     |  0.019 |      0.231 | 12.23  |     12.347 |      4426 |     4371 |
| blm_aim   | cookie_r22.9m | richness     | NumSpp_Total_n            |  0.17  |      0.446 |  7.12  |      7.814 |      4511 |     4456 |
| ofo_trees | cookie_r30m   | basal_area   | live_ba_m2ha              | -0.24  |      0.377 | 21.005 |     18.864 |        75 |       22 |
| ofo_trees | cookie_r30m   | basal_area   | snag_ba_m2ha              | -0.447 |      0.46  |  8.162 |      6.785 |        73 |       22 |
| ofo_trees | cookie_r30m   | basal_area   | conifer_ba_m2ha           |  0.102 |      0.474 | 21.352 |     22.528 |        75 |       22 |
| ofo_trees | cookie_r30m   | basal_area   | hardwood_ba_m2ha          |  0.698 |      0.704 |  6.165 |     11.22  |        75 |       22 |
| ofo_trees | cookie_r30m   | size_density | qmd_cm                    |  0.672 |      0.916 |  7.657 |     13.359 |        74 |       22 |
| ofo_trees | cookie_r30m   | size_density | large_tree_density_per_ha |  0.688 |      0.777 | 12.682 |     22.69  |        75 |       22 |
| ofo_trees | cookie_r30m   | size_density | live_tree_density_per_ha  |  0.309 |      0.781 | 90.918 |    109.35  |        75 |       22 |
| ofo_trees | cookie_r30m   | height       | top_height_m              |  0.349 |      0.857 |  4.865 |      6.031 |        72 |       22 |
