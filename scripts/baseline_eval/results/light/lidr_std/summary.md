# lidr_std: linear probe results

Test rows only (the datasets' spatial hold-out). `frac clipped` = share of rows whose survey year is outside the imagery years and uses the nearest available year. `score` is the macro average over classes / species / targets; the range columns give the lowest - highest per-class (F1), per-species (AUROC, AP) or per-target (R2) value.

## multiclass (score = bal_acc)

| task                |   score | f1 range (per class)   |   min_count | pooling     |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   bal_acc |   macro_f1 |   acc |   chance |   n_classes |
|:--------------------|--------:|:-----------------------|------------:|:------------|----------:|---------:|-----------------:|--------------------:|----------:|-----------:|------:|---------:|------------:|
| nlcd                |   0.28  | 0.04 - 0.50            |           1 | cookie_r15m |       414 |      421 |               57 |               0.187 |     0.28  |      0.259 | 0.298 |    0.067 |          15 |
| lfrdb_ecosys        |   0.062 | 0.00 - 0.46            |           1 | cookie_r50m |      3752 |     3558 |              717 |               0.996 |     0.062 |      0.03  | 0.047 |    0.009 |         109 |
| lfrdb_nvc_group     |   0.063 | 0.00 - 0.42            |           1 | cookie_r50m |      3752 |     3557 |              717 |               0.996 |     0.063 |      0.027 | 0.034 |    0.009 |         111 |
| nps_vmi_macrogroup  |   0.136 | 0.00 - 0.40            |           1 | cookie_r30m |      3334 |     2425 |              349 |               0.624 |     0.136 |      0.075 | 0.083 |    0.018 |          55 |
| nps_vmi_group       |   0.117 | 0.00 - 0.56            |           1 | cookie_r30m |      3334 |     2425 |              349 |               0.624 |     0.117 |      0.067 | 0.071 |    0.011 |          94 |
| vegbench_formation  |   0.146 | 0.00 - 0.30            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.146 |      0.093 | 0.171 |    0.062 |          16 |
| vegbench_division   |   0.143 | 0.00 - 0.31            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.143 |      0.086 | 0.153 |    0.048 |          21 |
| vegbench_macrogroup |   0.122 | 0.00 - 0.66            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.122 |      0.07  | 0.119 |    0.026 |          38 |
| vegbench_group      |   0.084 | 0.00 - 0.52            |           1 | cookie_r50m |      5843 |     3106 |              491 |               0.472 |     0.084 |      0.04  | 0.066 |    0.014 |          72 |

## multilabel (score = mean_auroc)

| task                     |   score |   mean_ap | auroc range (per species)   | ap range (per species)   |   min_count | pooling      |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_auroc |   mean_prevalence |   n_species |
|:-------------------------|--------:|----------:|:----------------------------|:-------------------------|------------:|:-------------|----------:|---------:|-----------------:|--------------------:|-------------:|------------------:|------------:|
| bbs_occurrence           |   0.719 |     0.047 | 0.01 - 1.00                 | 0.00 - 0.61              |           1 | cookie_r100m |      6450 |     6484 |                0 |               0.215 |        0.719 |             0.017 |         358 |
| butterflies_occurrence   |   0.531 |     0.179 | 0.03 - 0.97                 | 0.01 - 0.85              |           1 | cookie_r50m  |       135 |      129 |                1 |               0.343 |        0.531 |             0.136 |         214 |
| snapshot_usa_occurrence  |   0.696 |     0.078 | 0.08 - 1.00                 | 0.00 - 0.90              |           1 | cookie_r100m |      1568 |     1721 |              120 |               0     |        0.696 |             0.035 |         148 |
| satbird_winter_occupancy |   0.724 |     0.145 | 0.07 - 1.00                 | 0.00 - 0.87              |           1 | cookie_r100m |     32887 |     5883 |             1744 |               0     |        0.724 |             0.087 |         584 |

## regression (score = mean_r2)

| task      |   score |   r2__cover_gap |   r2__height |   r2__richness |   r2__basal_area |   r2__size_density | r2 range (per target)   |   min_count | pooling       |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|----------------:|-------------:|---------------:|-----------------:|-------------------:|:------------------------|------------:|:--------------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| blm_aim   |     nan |           0.042 |        0.233 |          0.047 |          nan     |            nan     | 0.02 - 0.55             |         nan | cookie_r22.9m |      4511 |     4456 |              944 |               0.094 |     0.114 |           0.283 |           8 |
| ofo_trees |     nan |         nan     |        0.736 |        nan     |            0.462 |              0.515 | 0.00 - 0.76             |         nan | cookie_r30m   |        82 |       23 |                4 |               0     |     0.516 |           0.665 |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling       | group        | target                    |    r2 |   spearman |   rmse |   test_std |   n_train |   n_test |
|:----------|:--------------|:-------------|:--------------------------|------:|-----------:|-------:|-----------:|----------:|---------:|
| blm_aim   | cookie_r22.9m | cover_gap    | TotalFoliarCover_pct      | 0.038 |      0.196 | 22.228 |     22.668 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m | cover_gap    | AH_ShrubCover_pct         | 0.046 |      0.254 | 13.325 |     13.645 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m | cover_gap    | AH_SagebrushCover_pct     | 0.053 |      0.221 | 11.856 |     12.181 |      4511 |     4456 |
| blm_aim   | cookie_r22.9m | cover_gap    | GapCover_101_plus_pct     | 0.029 |      0.189 | 26.017 |     26.399 |      4057 |     4026 |
| blm_aim   | cookie_r22.9m | height       | Hgt_Woody_Avg_cm          | 0.553 |      0.639 | 48.672 |     72.772 |      4139 |     4112 |
| blm_aim   | cookie_r22.9m | height       | Hgt_Shrub_Avg_cm          | 0.129 |      0.443 | 24.243 |     25.975 |      3976 |     3910 |
| blm_aim   | cookie_r22.9m | height       | Hgt_Herbaceous_Avg_cm     | 0.017 |      0.121 | 12.241 |     12.347 |      4426 |     4371 |
| blm_aim   | cookie_r22.9m | richness     | NumSpp_Total_n            | 0.047 |      0.204 |  7.63  |      7.814 |      4511 |     4456 |
| ofo_trees | cookie_r30m   | basal_area   | live_ba_m2ha              | 0.515 |      0.635 | 13.143 |     18.864 |        75 |       22 |
| ofo_trees | cookie_r30m   | basal_area   | snag_ba_m2ha              | 0.005 |      0.461 |  6.769 |      6.785 |        73 |       22 |
| ofo_trees | cookie_r30m   | basal_area   | conifer_ba_m2ha           | 0.568 |      0.813 | 14.804 |     22.528 |        75 |       22 |
| ofo_trees | cookie_r30m   | basal_area   | hardwood_ba_m2ha          | 0.759 |      0.438 |  5.507 |     11.22  |        75 |       22 |
| ofo_trees | cookie_r30m   | size_density | qmd_cm                    | 0.69  |      0.805 |  7.434 |     13.359 |        74 |       22 |
| ofo_trees | cookie_r30m   | size_density | large_tree_density_per_ha | 0.459 |      0.643 | 16.686 |     22.69  |        75 |       22 |
| ofo_trees | cookie_r30m   | size_density | live_tree_density_per_ha  | 0.394 |      0.667 | 85.099 |    109.35  |        75 |       22 |
| ofo_trees | cookie_r30m   | height       | top_height_m              | 0.736 |      0.862 |  3.099 |      6.031 |        72 |       22 |
