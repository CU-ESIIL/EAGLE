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
| satbird_winter_occupancy |   0.724 |     0.145 | 0.05 - 1.00                 | 0.00 - 0.87              |           1 | cookie_r100m |     32887 |     5883 |             1744 |               0     |        0.724 |             0.087 |         584 |

## regression (score = mean_r2)

| task      |   score |   r2__basal_area |   r2__size_density |   r2__height | r2 range (per target)   |   min_count | pooling     |   n_train |   n_test |   n_no_embedding |   frac_year_clipped |   mean_r2 |   mean_spearman |   n_targets |
|:----------|--------:|-----------------:|-------------------:|-------------:|:------------------------|------------:|:------------|----------:|---------:|-----------------:|--------------------:|----------:|----------------:|------------:|
| ofo_trees |     nan |            0.462 |              0.515 |        0.736 | 0.00 - 0.76             |         nan | cookie_r30m |        82 |       23 |                4 |                   0 |     0.516 |           0.665 |           8 |

## regression tasks with target groups: R2 per target (score blank above; the targets measure different things, so `r2__<group>` = mean R2 within a group is reported instead of one mean)

| task      | pooling     | group        | target                    |    r2 |   spearman |   rmse |   test_std |   n_train |   n_test |
|:----------|:------------|:-------------|:--------------------------|------:|-----------:|-------:|-----------:|----------:|---------:|
| ofo_trees | cookie_r30m | basal_area   | live_ba_m2ha              | 0.515 |      0.635 | 13.143 |     18.864 |        75 |       22 |
| ofo_trees | cookie_r30m | basal_area   | snag_ba_m2ha              | 0.005 |      0.461 |  6.769 |      6.785 |        73 |       22 |
| ofo_trees | cookie_r30m | basal_area   | conifer_ba_m2ha           | 0.568 |      0.813 | 14.804 |     22.528 |        75 |       22 |
| ofo_trees | cookie_r30m | basal_area   | hardwood_ba_m2ha          | 0.759 |      0.438 |  5.507 |     11.22  |        75 |       22 |
| ofo_trees | cookie_r30m | size_density | qmd_cm                    | 0.69  |      0.805 |  7.434 |     13.359 |        74 |       22 |
| ofo_trees | cookie_r30m | size_density | large_tree_density_per_ha | 0.459 |      0.643 | 16.686 |     22.69  |        75 |       22 |
| ofo_trees | cookie_r30m | size_density | live_tree_density_per_ha  | 0.394 |      0.667 | 85.099 |    109.35  |        75 |       22 |
| ofo_trees | cookie_r30m | height       | top_height_m              | 0.736 |      0.862 |  3.099 |      6.031 |        72 |       22 |
