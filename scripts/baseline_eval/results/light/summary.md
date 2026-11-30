# Baseline results: score per task and feature type

**Light probe**: one fit per task at a fixed l2 (no CV), all classes (min_count 1), features only. Quick and comparable across feature types, not final numbers.

Test rows of the spatial hold-out. `score` names the metric (bal_acc = balanced accuracy, mean_auroc, mean_r2); `min_count` is the class-set scenario (20 = classes with >= 20 rows in train and test, 1 = all). Blank = not run for that feature type. Per-model detail: `results/<model>/summary.md`; per-target spread: `per_target.md`.

| task                                  |   min_count (0 = n/a) | score           |   alphaearth_center |   forpt |   lidr_std |   lidr_std_terrain |   location_rff |   naip_clay |
|:--------------------------------------|----------------------:|:----------------|--------------------:|--------:|-----------:|-------------------:|---------------:|------------:|
| nlcd                                  |                     1 | bal_acc         |               0.591 |   0.233 |      0.28  |              0.332 |          0.188 |       0.469 |
| lfrdb_ecosys                          |                     1 | bal_acc         |               0.244 |   0.106 |      0.062 |              0.102 |          0.105 |       0.124 |
| lfrdb_nvc_group                       |                     1 | bal_acc         |               0.221 |   0.105 |      0.063 |              0.09  |          0.113 |       0.122 |
| nps_vmi_macrogroup                    |                     1 | bal_acc         |               0.372 |   0.209 |      0.136 |              0.251 |          0.173 |       0.253 |
| nps_vmi_group                         |                     1 | bal_acc         |               0.353 |   0.164 |      0.117 |              0.161 |          0.114 |       0.23  |
| vegbench_formation                    |                     1 | bal_acc         |               0.414 |   0.239 |      0.146 |              0.185 |          0.162 |       0.3   |
| vegbench_division                     |                     1 | bal_acc         |               0.433 |   0.257 |      0.143 |              0.209 |          0.169 |       0.293 |
| vegbench_macrogroup                   |                     1 | bal_acc         |               0.344 |   0.191 |      0.122 |              0.215 |          0.181 |       0.249 |
| vegbench_group                        |                     1 | bal_acc         |               0.293 |   0.15  |      0.084 |              0.151 |          0.125 |       0.193 |
| bbs_occurrence                        |                     1 | mean_auroc      |               0.899 |   0.704 |      0.719 |              0.767 |          0.859 |       0.836 |
| butterflies_occurrence                |                     1 | mean_auroc      |               0.734 |   0.529 |      0.531 |              0.585 |          0.779 |       0.725 |
| snapshot_usa_occurrence               |                     1 | mean_auroc      |               0.771 |   0.655 |      0.696 |              0.725 |          0.746 |       0.694 |
| satbird_winter_occupancy              |                     1 | mean_auroc      |               0.925 |   0.791 |      0.724 |              0.808 |          0.893 |       0.912 |
| blm_aim [cover_gap]                   |                     0 | mean r2 (group) |               0.583 |   0.118 |            |                    |          0.288 |       0.498 |
| blm_aim [height]                      |                     0 | mean r2 (group) |               0.407 |   0.249 |            |                    |          0.172 |       0.303 |
| blm_aim [richness]                    |                     0 | mean r2 (group) |               0.296 |   0.17  |            |                    |          0.145 |       0.22  |
| blm_aim / AH_SagebrushCover_pct       |                     0 | r2              |               0.533 |   0.152 |            |                    |          0.245 |       0.528 |
| blm_aim / AH_ShrubCover_pct           |                     0 | r2              |               0.546 |   0.169 |            |                    |          0.161 |       0.501 |
| blm_aim / GapCover_101_plus_pct       |                     0 | r2              |               0.588 |   0.063 |            |                    |          0.369 |       0.457 |
| blm_aim / Hgt_Herbaceous_Avg_cm       |                     0 | r2              |               0.411 |   0.019 |            |                    |          0.224 |       0.245 |
| blm_aim / Hgt_Shrub_Avg_cm            |                     0 | r2              |               0.347 |   0.182 |            |                    |          0.169 |       0.264 |
| blm_aim / Hgt_Woody_Avg_cm            |                     0 | r2              |               0.463 |   0.547 |            |                    |          0.122 |       0.401 |
| blm_aim / NumSpp_Total_n              |                     0 | r2              |               0.296 |   0.17  |            |                    |          0.145 |       0.22  |
| blm_aim / TotalFoliarCover_pct        |                     0 | r2              |               0.664 |   0.086 |            |                    |          0.378 |       0.506 |
| ofo_trees [basal_area]                |                     0 | mean r2 (group) |               0.345 |   0.028 |      0.462 |              0.641 |         -0.155 |      -0.322 |
| ofo_trees [height]                    |                     0 | mean r2 (group) |               0.266 |   0.349 |      0.736 |              0.77  |         -1.848 |      -0.45  |
| ofo_trees [size_density]              |                     0 | mean r2 (group) |               0.019 |   0.556 |      0.515 |              0.515 |         -0.175 |      -0.001 |
| ofo_trees / conifer_ba_m2ha           |                     0 | r2              |               0.425 |   0.102 |      0.568 |              0.81  |          0.064 |      -0.027 |
| ofo_trees / hardwood_ba_m2ha          |                     0 | r2              |               0.636 |   0.698 |      0.759 |              0.728 |          0.117 |      -0.001 |
| ofo_trees / large_tree_density_per_ha |                     0 | r2              |              -0.016 |   0.688 |      0.459 |              0.489 |         -0.028 |       0.06  |
| ofo_trees / live_ba_m2ha              |                     0 | r2              |               0.276 |  -0.24  |      0.515 |              0.772 |         -0.537 |      -0.268 |
| ofo_trees / live_tree_density_per_ha  |                     0 | r2              |               0.061 |   0.309 |      0.394 |              0.415 |         -0.386 |      -0.336 |
| ofo_trees / qmd_cm                    |                     0 | r2              |               0.01  |   0.672 |      0.69  |              0.64  |         -0.112 |       0.272 |
| ofo_trees / snag_ba_m2ha              |                     0 | r2              |               0.042 |  -0.447 |      0.005 |              0.253 |         -0.263 |      -0.992 |
| ofo_trees / top_height_m              |                     0 | r2              |               0.266 |   0.349 |      0.736 |              0.77  |         -1.848 |      -0.45  |
