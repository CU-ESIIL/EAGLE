# Per-target results

**Light probe** (one fit per task at a fixed l2, all classes, features only); not final numbers. Test rows of the spatial hold-out, all-classes scenario (min_count 1). Multiclass: one-vs-rest F1 per class; multilabel: AUROC per species; regression: R2 per target. `n_test` = positive (or, for regression, all) test rows. Task-level scores: `summary.md`.

## bbs_occurrence

Per-target metric: **auroc**; 346 targets.

| model                 |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:----------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center     |         346 |  0.897 | 0.744 | 0.848 |    0.93  | 0.975 | 0.99  |                193 |                 0.885 |
| alphaearth_center+loc |         346 |  0.896 | 0.741 | 0.843 |    0.931 | 0.977 | 0.993 |                193 |                 0.877 |
| forpt                 |         346 |  0.698 | 0.492 | 0.622 |    0.716 | 0.809 | 0.892 |                193 |                 0.713 |
| forpt+loc             |         346 |  0.852 | 0.665 | 0.783 |    0.881 | 0.951 | 0.989 |                193 |                 0.841 |
| lidr_std              |         346 |  0.718 | 0.526 | 0.638 |    0.735 | 0.823 | 0.898 |                193 |                 0.728 |
| lidr_std+loc          |         346 |  0.869 | 0.715 | 0.815 |    0.892 | 0.961 | 0.992 |                193 |                 0.854 |
| lidr_std_terrain      |         346 |  0.762 | 0.598 | 0.684 |    0.782 | 0.867 | 0.932 |                193 |                 0.77  |
| lidr_std_terrain+loc  |         346 |  0.868 | 0.686 | 0.809 |    0.896 | 0.965 | 0.992 |                193 |                 0.856 |
| location_rff          |         346 |  0.857 | 0.688 | 0.799 |    0.883 | 0.957 | 0.992 |                193 |                 0.838 |
| naip_clay             |         342 |  0.838 | 0.674 | 0.762 |    0.876 | 0.938 | 0.973 |                191 |                 0.836 |
| naip_clay+loc         |         342 |  0.884 | 0.732 | 0.827 |    0.92  | 0.966 | 0.991 |                191 |                 0.865 |

Highest and lowest auroc per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                 | highest                                                                                | lowest                                                                                     |
|:----------------------|:---------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------|
| alphaearth_center     | California Towhee 0.99 (24); Lesser Nighthawk 0.99 (25); Pacific Wren 0.99 (15)        | Turkey Vulture 0.46 (16); Black-crowned Night Heron 0.57 (11); Wood Duck 0.63 (12)         |
| alphaearth_center+loc | California Towhee 1.00 (24); Lesser Nighthawk 0.99 (25); Pacific Wren 0.99 (15)        | Black-crowned Night Heron 0.60 (11); Turkey Vulture 0.62 (16); Downy Woodpecker 0.63 (22)  |
| forpt                 | Pacific Wren 0.94 (15); Steller's Jay 0.93 (15); Varied Thrush 0.92 (17)               | Red-shouldered Hawk 0.41 (12); Great Egret 0.43 (12); Black-crowned Night Heron 0.45 (11)  |
| forpt+loc             | Varied Thrush 1.00 (17); California Towhee 0.99 (24); White-throated Sparrow 0.99 (38) | Red-tailed Hawk 0.56 (33); Great Blue Heron 0.56 (53); White-breasted Nuthatch 0.57 (16)   |
| lidr_std              | Pacific Wren 0.96 (15); Lark Bunting 0.91 (36); Mourning Warbler 0.91 (12)             | Black-crowned Night Heron 0.47 (11); Turkey Vulture 0.48 (16); Canada Goose 0.49 (54)      |
| lidr_std+loc          | Varied Thrush 0.99 (17); Pyrrhuloxia 0.99 (13); California Towhee 0.99 (24)            | Red-tailed Hawk 0.52 (33); Black-crowned Night Heron 0.57 (11); Great Blue Heron 0.60 (53) |
| lidr_std_terrain      | Green-tailed Towhee 0.97 (32); Sage Thrasher 0.96 (41); Mountain Chickadee 0.95 (24)   | Turkey Vulture 0.45 (16); Canada Goose 0.52 (54); Wild Turkey 0.52 (84)                    |
| lidr_std_terrain+loc  | Pyrrhuloxia 0.99 (13); California Towhee 0.99 (24); Lesser Nighthawk 0.99 (25)         | Red-tailed Hawk 0.54 (33); Black-crowned Night Heron 0.57 (11); Chimney Swift 0.61 (27)    |
| location_rff          | Pyrrhuloxia 0.99 (13); California Towhee 0.99 (24); White-throated Sparrow 0.99 (38)   | White-breasted Nuthatch 0.49 (16); Red-tailed Hawk 0.50 (33); Loggerhead Shrike 0.54 (16)  |
| naip_clay             | Pyrrhuloxia 0.98 (13); Pacific Wren 0.98 (12); Gambel's Quail 0.97 (21)                | Turkey Vulture 0.46 (16); Canada Goose 0.59 (54); Great Horned Owl 0.59 (158)              |
| naip_clay+loc         | Pacific Wren 1.00 (12); Pyrrhuloxia 0.99 (13); California Towhee 0.99 (24)             | Red-tailed Hawk 0.60 (33); Great Horned Owl 0.60 (158); Turkey Vulture 0.61 (16)           |

## nlcd

Per-target metric: **f1**; 15 targets.

| target                       |   n_test |   forpt |   forpt+loc |   lidr_std |   lidr_std+loc |   lidr_std_terrain |   lidr_std_terrain+loc |   location_rff |   naip_clay |   naip_clay+loc |
|:-----------------------------|---------:|--------:|------------:|-----------:|---------------:|-------------------:|-----------------------:|---------------:|------------:|----------------:|
| Barren Land                  |        8 |   0     |       0     |      0.105 |          0     |              0.174 |                  0     |          0.069 |       0.5   |           0.348 |
| Cultivated Crops             |       46 |   0.353 |       0.396 |      0.491 |          0.382 |              0.514 |                  0.368 |          0.233 |       0.769 |           0.742 |
| Deciduous Forest             |       29 |   0.241 |       0.316 |      0.5   |          0.355 |              0.456 |                  0.369 |          0.239 |       0.345 |           0.421 |
| Developed, High Intensity    |       11 |   0     |       0     |      0.25  |          0     |              0.211 |                  0     |          0.083 |       0.444 |           0.467 |
| Developed, Low Intensity     |       19 |   0.067 |       0.24  |      0.077 |          0.167 |              0.069 |                  0.167 |          0.138 |       0.071 |           0.231 |
| Developed, Medium Intensity  |       20 |   0.258 |       0.45  |      0.37  |          0.4   |              0.444 |                  0.35  |          0.261 |       0.303 |           0.529 |
| Developed, Open Space        |       40 |   0.132 |       0.215 |      0.038 |          0.214 |              0.111 |                  0.289 |          0.129 |       0.366 |           0.367 |
| Emergent Herbaceous Wetlands |       31 |   0.24  |       0.231 |      0.215 |          0.264 |              0.261 |                  0.218 |          0.12  |       0.549 |           0.468 |
| Evergreen Forest             |       53 |   0.536 |       0.583 |      0.421 |          0.532 |              0.549 |                  0.542 |          0.308 |       0.574 |           0.62  |
| Grassland/Herbaceous         |       57 |   0.295 |       0.434 |      0.306 |          0.407 |              0.422 |                  0.372 |          0.374 |       0.582 |           0.649 |
| Mixed Forest                 |       27 |   0.4   |       0.41  |      0.245 |          0.267 |              0.391 |                  0.273 |          0.053 |       0.367 |           0.298 |
| Open Water                   |       19 |   0.211 |       0.211 |      0.324 |          0.2   |              0.353 |                  0.19  |          0.053 |       0.611 |           0.579 |
| Pasture/Hay                  |       24 |   0.138 |       0.125 |      0.122 |          0.218 |              0.131 |                  0.214 |          0.182 |       0.356 |           0.407 |
| Shrub/Scrub                  |       46 |   0.36  |       0.404 |      0.176 |          0.317 |              0.233 |                  0.282 |          0.264 |       0.571 |           0.479 |
| Woody Wetlands               |       18 |   0.424 |       0.324 |      0.238 |          0.229 |              0.316 |                  0.195 |          0.213 |       0.421 |           0.316 |

## lfrdb_ecosys

Per-target metric: **f1**; 112 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |         109 |  0.078 |     0 |     0 |        0 | 0.125 | 0.267 |                 45 |                 0.125 |
| forpt+loc            |         109 |  0.136 |     0 |     0 |        0 | 0.213 | 0.46  |                 45 |                 0.153 |
| lidr_std             |         109 |  0.03  |     0 |     0 |        0 | 0.012 | 0.101 |                 45 |                 0.056 |
| lidr_std+loc         |         109 |  0.113 |     0 |     0 |        0 | 0.182 | 0.4   |                 45 |                 0.141 |
| lidr_std_terrain     |         109 |  0.053 |     0 |     0 |        0 | 0.069 | 0.188 |                 45 |                 0.095 |
| lidr_std_terrain+loc |         109 |  0.121 |     0 |     0 |        0 | 0.211 | 0.417 |                 45 |                 0.164 |
| location_rff         |         112 |  0.053 |     0 |     0 |        0 | 0.041 | 0.198 |                 50 |                 0.055 |
| naip_clay            |          96 |  0.105 |     0 |     0 |        0 | 0.14  | 0.362 |                 50 |                 0.154 |
| naip_clay+loc        |          96 |  0.102 |     0 |     0 |        0 | 0.148 | 0.364 |                 50 |                 0.154 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                                                                                                                    | lowest                                                                                                                                                                                           |
|:---------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| forpt                | California Coastal Redwood Forest 0.47 (86); Central Interior Highlands Calcareous Glade and Barrens 0.37 (24); Ozark-Ouachita Dry-Mesic Oak Forest 0.31 (68)                              | Laurentian-Acadian Freshwater Marsh 0.00 (10); Inter-Mountain Basins Volcanic Rock and Cinder Land 0.00 (22); Inter-Mountain Basins Semi-Desert Grassland 0.00 (289)                             |
| forpt+loc            | California Coastal Redwood Forest 0.49 (86); Southern Atlantic Coastal Plain Maritime Forest 0.48 (16); North-Central Interior Dry-Mesic Oak Forest and Woodland 0.47 (35)                 | Inter-Mountain Basins Mixed Salt Desert Scrub 0.00 (88); Mediterranean California Subalpine Meadow 0.00 (12); Northern & Central Native Ruderal Forest 0.00 (15)                                 |
| lidr_std             | California Coastal Redwood Forest 0.46 (86); Laurentian-Acadian Northern Hardwood Forest 0.27 (36); North Pacific Oak Woodland 0.25 (14)                                                   | Temperate Pacific Tidal Salt and Brackish Marsh 0.00 (34); Mediterranean California Mixed Oak Woodland 0.00 (29); Temperate Pacific Subalpine-Montane Wet Meadow 0.00 (40)                       |
| lidr_std+loc         | Southeastern Ruderal Grassland & Shrubland 0.63 (65); Ozark-Ouachita Shortleaf Pine-Oak Forest and Woodland 0.55 (13); California Coastal Redwood Forest 0.48 (86)                         | Inter-Mountain Basins Volcanic Rock and Cinder Land 0.00 (22); Northern & Central Native Ruderal Forest 0.00 (15); nan 0.00 (25)                                                                 |
| lidr_std_terrain     | California Coastal Redwood Forest 0.46 (86); Ozark-Ouachita Shortleaf Pine-Oak Forest and Woodland 0.40 (13); Laurentian-Acadian Northern Hardwood Forest 0.31 (36)                        | Temperate Pacific Tidal Salt and Brackish Marsh 0.00 (34); Laurentian-Acadian Freshwater Marsh 0.00 (10); Inter-Mountain Basins Volcanic Rock and Cinder Land 0.00 (22)                          |
| lidr_std_terrain+loc | Southeastern Ruderal Grassland & Shrubland 0.66 (65); Ozark-Ouachita Shortleaf Pine-Oak Forest and Woodland 0.52 (13); California Coastal Redwood Forest 0.51 (86)                         | Temperate Pacific Tidal Salt and Brackish Marsh 0.00 (34); Northern & Central Native Ruderal Forest 0.00 (15); Northern and Central California Dry-Mesic Chaparral 0.00 (50)                     |
| location_rff         | Temperate Pacific Tidal Salt and Brackish Marsh 0.49 (64); Southeastern Ruderal Grassland & Shrubland 0.35 (87); Atlantic Coastal Plain Streamhead Seepage Swamp-Pocosin-Baygall 0.29 (12) | Laurentian-Acadian Wet Meadow-Shrub Swamp 0.00 (45); Northern & Central Native Ruderal Forest 0.00 (15); Northern and Central California Dry-Mesic Chaparral 0.00 (53)                           |
| naip_clay            | Temperate Pacific Tidal Salt and Brackish Marsh 0.75 (64); Southeastern Ruderal Grassland & Shrubland 0.57 (87); Ozark-Ouachita Dry-Mesic Oak Forest 0.54 (68)                             | Laurentian-Acadian Wet Meadow-Shrub Swamp 0.00 (45); Mediterranean California Subalpine Meadow 0.00 (12); Mediterranean California Lower Montane Black Oak-Conifer Forest and Woodland 0.00 (15) |
| naip_clay+loc        | Ozark-Ouachita Dry-Mesic Oak Forest 0.54 (68); California Coastal Redwood Forest 0.53 (89); Southeastern Ruderal Grassland & Shrubland 0.52 (87)                                           | Great Basin & Intermountain Introduced Annual and Biennial Forbland 0.00 (13); nan 0.00 (30); Laurentian-Acadian Northern Pine-(Oak) Forest 0.00 (37)                                            |

## lfrdb_nvc_group

Per-target metric: **f1**; 114 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |         111 |  0.08  |     0 |     0 |        0 | 0.131 | 0.233 |                 49 |                 0.113 |
| forpt+loc            |         111 |  0.119 |     0 |     0 |        0 | 0.219 | 0.364 |                 49 |                 0.146 |
| lidr_std             |         111 |  0.027 |     0 |     0 |        0 | 0     | 0.092 |                 49 |                 0.042 |
| lidr_std+loc         |         111 |  0.112 |     0 |     0 |        0 | 0.154 | 0.4   |                 49 |                 0.114 |
| lidr_std_terrain     |         111 |  0.042 |     0 |     0 |        0 | 0.048 | 0.148 |                 49 |                 0.062 |
| lidr_std_terrain+loc |         111 |  0.126 |     0 |     0 |        0 | 0.207 | 0.433 |                 49 |                 0.132 |
| location_rff         |         114 |  0.063 |     0 |     0 |        0 | 0.047 | 0.202 |                 56 |                 0.068 |
| naip_clay            |         100 |  0.097 |     0 |     0 |        0 | 0.147 | 0.325 |                 56 |                 0.121 |
| naip_clay+loc        |         100 |  0.101 |     0 |     0 |        0 | 0.167 | 0.318 |                 56 |                 0.144 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                                                                                                           | lowest                                                                                                                                                                                   |
|:---------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| forpt                | California Coastal Redwood Forest 0.46 (79); Central & Southern California Coastal Sage Scrub 0.37 (145); Chinkapin Oak-Shumard Oak-Blue Ash Alkaline Forest 0.29 (49)            | Appalachian & Interior Mesic Forest 0.00 (28); Unclassified Shrub-Steppe 0.00 (12); Piedmont & Central Atlantic Coastal Plain Oak Forest 0.00 (16)                                       |
| forpt+loc            | Southeastern Ruderal Grassland & Shrubland 0.52 (65); California Coastal Redwood Forest 0.51 (79); Live Oak - Hickory - Palmetto Forest 0.46 (16)                                 | Intermountain Semi-Desert Grassland 0.00 (52); Appalachian Oak / Chestnut Forest 0.00 (54); California Annual Grassland 0.00 (12)                                                        |
| lidr_std             | California Coastal Redwood Forest 0.42 (79); Cascadian Oregon White Oak - Conifer Forest & Woodland 0.31 (27); Northern & Central Native Ruderal Flooded & Swamp Forest 0.21 (18) | Appalachian & Interior Mesic Forest 0.00 (28); Intermountain Basins Cliff Scree & Badland Sparse Vegetation 0.00 (52); Intermountain Mountain Big Sagebrush Shrubland & Steppe 0.00 (54) |
| lidr_std+loc         | California Coastal Redwood Forest 0.57 (79); Southeastern Ruderal Grassland & Shrubland 0.56 (65); Laurentian & Acadian Hardwood Forest 0.49 (38)                                 | Intermountain Semi-Desert Grassland 0.00 (52); Great Basin Pinyon - Juniper Woodland 0.00 (26); Interior West Riparian Forest & Woodland 0.00 (10)                                       |
| lidr_std_terrain     | California Coastal Redwood Forest 0.46 (79); Cascadian Oregon White Oak - Conifer Forest & Woodland 0.30 (27); Northern & Central Native Ruderal Flooded & Swamp Forest 0.26 (18) | Appalachian & Interior Mesic Forest 0.00 (28); Intermountain Basins Cliff Scree & Badland Sparse Vegetation 0.00 (52); Intermountain Mountain Big Sagebrush Shrubland & Steppe 0.00 (54) |
| lidr_std_terrain+loc | Southeastern Ruderal Grassland & Shrubland 0.64 (65); California Coastal Redwood Forest 0.55 (79); Laurentian & Acadian Hardwood Forest 0.46 (38)                                 | Intermountain Semi-Desert Grassland 0.00 (52); Appalachian Oak / Chestnut Forest 0.00 (54); California Annual Grassland 0.00 (12)                                                        |
| location_rff         | Temperate Pacific Tidal Salt & Brackish Marsh 0.59 (65); Southern Great Plains Tallgrass Prairie 0.52 (16); North-Central Oak - Hickory Forest & Woodland 0.43 (31)               | Intermountain Shadscale - Saltbush Scrub 0.00 (69); Interior West Riparian Forest & Woodland 0.00 (10); Intermountain Basins Cliff Scree & Badland Sparse Vegetation 0.00 (52)           |
| naip_clay            | Temperate Pacific Tidal Salt & Brackish Marsh 0.76 (65); Live Oak - Hickory - Palmetto Forest 0.52 (16); Southeastern Ruderal Grassland & Shrubland 0.51 (83)                     | Appalachian & Interior Mesic Forest 0.00 (28); Intermountain Mountain Big Sagebrush Shrubland & Steppe 0.00 (54); Intermountain Semi-Desert Grassland 0.00 (52)                          |
| naip_clay+loc        | Temperate Pacific Tidal Salt & Brackish Marsh 0.79 (65); Southeastern Ruderal Grassland & Shrubland 0.54 (83); California Coastal Redwood Forest 0.49 (80)                        | Appalachian & Interior Mesic Forest 0.00 (28); Great Lakes Pine Barrens 0.00 (30); Intermountain Basins Cliff Scree & Badland Sparse Vegetation 0.00 (52)                                |

## nps_vmi_macrogroup

Per-target metric: **f1**; 57 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |          55 |  0.161 |     0 | 0     |    0.127 | 0.238 | 0.395 |                 39 |                 0.204 |
| forpt+loc            |          55 |  0.243 |     0 | 0     |    0.195 | 0.367 | 0.58  |                 39 |                 0.292 |
| lidr_std             |          55 |  0.075 |     0 | 0     |    0.033 | 0.098 | 0.193 |                 39 |                 0.092 |
| lidr_std+loc         |          55 |  0.199 |     0 | 0     |    0.128 | 0.301 | 0.536 |                 39 |                 0.241 |
| lidr_std_terrain     |          55 |  0.154 |     0 | 0.017 |    0.114 | 0.215 | 0.35  |                 39 |                 0.176 |
| lidr_std_terrain+loc |          55 |  0.249 |     0 | 0.048 |    0.23  | 0.36  | 0.536 |                 39 |                 0.279 |
| location_rff         |          57 |  0.127 |     0 | 0     |    0     | 0.165 | 0.355 |                 39 |                 0.157 |
| naip_clay            |          57 |  0.222 |     0 | 0     |    0.161 | 0.434 | 0.54  |                 39 |                 0.251 |
| naip_clay+loc        |          57 |  0.225 |     0 | 0     |    0.16  | 0.352 | 0.542 |                 39 |                 0.259 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                                                                                                             | lowest                                                                                                                                                                                                       |
|:---------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| forpt                | Madrean Foothills Evergreen Woodland 0.60 (53); Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.59 (17); Southeastern Coastal Plain Evergreen Oak Forest 0.54 (257)  | Atlantic & Gulf Coastal Tidal Freshwater Marsh 0.00 (10); Southeastern North American Ruderal Flooded Forest & Swamp 0.00 (29); South-Central Oak - Pine Forest & Woodland 0.00 (31)                         |
| forpt+loc            | Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.91 (17); Madrean Foothills Evergreen Woodland 0.89 (53); Chihuahuan Semi-desert Grassland 0.76 (47)                  | Atlantic & Gulf Coastal Tidal Freshwater Marsh 0.00 (10); Western North American Ruderal Grassland & Shrubland 0.00 (18); Great Plains Mixedgrass Prairie 0.00 (54)                                          |
| lidr_std             | Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.40 (17); Eastern North American Ruderal Flooded Forest & Swamp 0.33 (15); Chihuahuan Semi-desert Grassland 0.30 (47) | Western North American Ruderal Marsh, Wet Meadow & Shrubland 0.00 (53); Southern-Central Appalachian Mesic Forest 0.00 (69); Southeastern North American Ruderal Forest 0.00 (114)                           |
| lidr_std+loc         | Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.94 (17); Chihuahuan Semi-desert Grassland 0.85 (47); Madrean Foothills Evergreen Woodland 0.81 (53)                  | Atlantic & Gulf Coastal Tidal Freshwater Marsh 0.00 (10); Western North American Ruderal Grassland & Shrubland 0.00 (18); Eastern North American-Great Plains Shallow Water Wetland 0.00 (10)                |
| lidr_std_terrain     | Madrean Foothills Evergreen Woodland 0.88 (53); Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.67 (17); Great Plains Floodplain Forest 0.43 (104)                   | Western North American Ruderal Marsh, Wet Meadow & Shrubland 0.00 (53); Southeastern North American Ruderal Flooded Forest & Swamp 0.00 (29); Western North American Ruderal Grassland & Shrubland 0.00 (18) |
| lidr_std_terrain+loc | Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.94 (17); Madrean Foothills Evergreen Woodland 0.91 (53); Chihuahuan Semi-desert Grassland 0.84 (47)                  | Atlantic & Gulf Coastal Tidal Freshwater Marsh 0.00 (10); Western Arid Ruderal Riparian Forest & Scrub 0.00 (12); Southeastern North American Ruderal Flooded Forest & Swamp 0.00 (29)                       |
| location_rff         | Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.94 (17); Madrean Foothills Evergreen Woodland 0.73 (58); Chihuahuan Semi-desert Grassland 0.65 (51)                  | Atlantic & Gulf Coastal Tidal Freshwater Marsh 0.00 (10); Western Arid Ruderal Riparian Forest & Scrub 0.00 (20); Southern Mesic Mixed Broadleaf Forest 0.00 (14)                                            |
| naip_clay            | Madrean Foothills Evergreen Woodland 0.87 (58); Chihuahuan Semi-desert Grassland 0.78 (51); Longleaf Pine Woodland 0.55 (155)                                                       | Great Plains Cliff & Rock Outcrop 0.00 (21); Eastern North American-Great Plains Shallow Water Wetland 0.00 (11); Western North American Ruderal Grassland & Shrubland 0.00 (22)                             |
| naip_clay+loc        | Madrean Foothills Evergreen Woodland 0.91 (58); Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.87 (17); Chihuahuan Semi-desert Grassland 0.85 (51)                  | Western North American Ruderal Grassland & Shrubland 0.00 (22); Western Arid Ruderal Riparian Forest & Scrub 0.00 (20); Eastern North American-Great Plains Shallow Water Wetland 0.00 (11)                  |

## nps_vmi_group

Per-target metric: **f1**; 96 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |          94 |  0.119 |     0 |     0 |    0.058 | 0.195 | 0.304 |                 51 |                 0.153 |
| forpt+loc            |          94 |  0.172 |     0 |     0 |    0.079 | 0.282 | 0.491 |                 51 |                 0.255 |
| lidr_std             |          94 |  0.067 |     0 |     0 |    0     | 0.083 | 0.177 |                 51 |                 0.082 |
| lidr_std+loc         |          94 |  0.161 |     0 |     0 |    0.052 | 0.269 | 0.457 |                 51 |                 0.211 |
| lidr_std_terrain     |          94 |  0.107 |     0 |     0 |    0.035 | 0.163 | 0.249 |                 51 |                 0.137 |
| lidr_std_terrain+loc |          94 |  0.181 |     0 |     0 |    0.108 | 0.299 | 0.486 |                 51 |                 0.236 |
| location_rff         |          96 |  0.072 |     0 |     0 |    0     | 0.049 | 0.273 |                 52 |                 0.118 |
| naip_clay            |          96 |  0.184 |     0 |     0 |    0.114 | 0.256 | 0.48  |                 52 |                 0.23  |
| naip_clay+loc        |          96 |  0.186 |     0 |     0 |    0.132 | 0.286 | 0.453 |                 52 |                 0.243 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                                                                                           | lowest                                                                                                                                                                             |
|:---------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| forpt                | Warm Desert Riparian Low Bosque & Shrubland 0.60 (17); Madrean Pinyon - Juniper Woodland 0.49 (44); Great Plains Cottonwood - Willow Floodplain Forest 0.47 (104) | Piedmont Oak Forest & Woodland 0.00 (22); Southeastern Native Ruderal Flooded Forest & Swamp 0.00 (28); North Atlantic Salt Marsh 0.00 (12)                                        |
| forpt+loc            | Warm Desert Riparian Low Bosque & Shrubland 0.91 (17); Madrean Pinyon - Juniper Woodland 0.81 (44); Chihuahuan Semi-desert Lowland Grassland 0.75 (15)            | Northern Great Plains Mesic Mixedgrass Prairie 0.00 (26); Ozark-Ouachita Mesic Forest 0.00 (34); Ozark-Ouachita Oak - Shortleaf Pine Woodland & Savanna 0.00 (37)                  |
| lidr_std             | Madrean Pinyon - Juniper Woodland 0.56 (44); Warm Desert Riparian Low Bosque & Shrubland 0.52 (17); Eastern Ruderal Flooded Forest & Swamp 0.42 (15)              | Western Ruderal Marsh, Wet Meadow & Shrubland 0.00 (53); South Atlantic & Gulf Coastal Dune Grassland & Strand 0.00 (52); Ozark-Ouachita Mesic Forest 0.00 (34)                    |
| lidr_std+loc         | Warm Desert Riparian Low Bosque & Shrubland 0.94 (17); Madrean Pinyon - Juniper Woodland 0.84 (44); Chihuahuan Gypsophilous Grassland & Desert Scrub 0.74 (15)    | Midwest Wet Prairie, Wet Meadow & Shrub Swamp 0.00 (13); Great Plains Bur Oak Forest & Woodland 0.00 (11); North-Central Beech - Maple - Basswood Forest 0.00 (41)                 |
| lidr_std_terrain     | Madrean Pinyon - Juniper Woodland 0.88 (44); Warm Desert Riparian Low Bosque & Shrubland 0.80 (17); Chihuahuan Desert Foothill-Piedmont Grassland 0.74 (17)       | Western Ruderal Marsh, Wet Meadow & Shrubland 0.00 (53); Northern Great Plains Wet Meadow, Marsh & Shrub Swamp 0.00 (23); Northern Great Plains Mesic Mixedgrass Prairie 0.00 (26) |
| lidr_std_terrain+loc | Warm Desert Riparian Low Bosque & Shrubland 0.94 (17); Madrean Pinyon - Juniper Woodland 0.85 (44); Chihuahuan Desert Foothill-Piedmont Grassland 0.76 (17)       | Eastern Freshwater Aquatic Vegetation 0.00 (10); North Atlantic Salt Marsh 0.00 (12); North-Central Beech - Maple - Basswood Forest 0.00 (41)                                      |
| location_rff         | Chihuahuan Gypsophilous Grassland & Desert Scrub 0.89 (17); Madrean Pinyon - Juniper Woodland 0.81 (47); Warm Desert Riparian Low Bosque & Shrubland 0.58 (17)    | Atlantic & Gulf Coastal Interdunal Swale 0.00 (135); Western Interior Ruderal Grassland & Shrubland 0.00 (22); North Atlantic Salt Marsh 0.00 (12)                                 |
| naip_clay            | Madrean Pinyon - Juniper Woodland 0.90 (47); Chihuahuan Gypsophilous Grassland & Desert Scrub 0.88 (17); Chihuahuan Desert Foothill-Piedmont Grassland 0.77 (19)  | Interior Low Plateau Oak Forest 0.00 (14); Piedmont Oak Forest & Woodland 0.00 (22); North-Central Beech - Maple - Basswood Forest 0.00 (49)                                       |
| naip_clay+loc        | Chihuahuan Gypsophilous Grassland & Desert Scrub 0.94 (17); Madrean Pinyon - Juniper Woodland 0.85 (47); Warm Desert Riparian Low Bosque & Shrubland 0.83 (17)    | Interior Low Plateau Oak Forest 0.00 (14); Ozark-Ouachita Oak - Shortleaf Pine Woodland & Savanna 0.00 (37); Western Arid Ruderal Lowland Riparian Forest & Scrub 0.00 (20)        |

## vegbench_formation

Per-target metric: **f1**; 16 targets.

| target                                                 |   n_test |   forpt |   forpt+loc |   lidr_std |   lidr_std+loc |   lidr_std_terrain |   lidr_std_terrain+loc |   location_rff |   naip_clay |   naip_clay+loc |
|:-------------------------------------------------------|---------:|--------:|------------:|-----------:|---------------:|-------------------:|-----------------------:|---------------:|------------:|----------------:|
| Alpine Scrub, Forb Meadow, and Grassland               |        1 |   0     |       0     |      0     |          0     |              0     |                  0     |          0     |       0     |           0     |
| Benthic Macroalgae Saltwater Vegetation                |        1 |   0     |       0     |      0     |          0     |              0     |                  0     |          0     |       0     |           0     |
| Cool Semi-Desert Scrub and Grassland                   |      275 |   0.299 |       0.52  |      0.007 |          0.513 |              0.402 |                  0.504 |          0.426 |       0.522 |           0.541 |
| Cool Temperate Forest                                  |      450 |   0.579 |       0.573 |      0.25  |          0.316 |              0.406 |                  0.455 |          0.013 |       0.515 |           0.529 |
| Freshwater Aquatic Vegetation                          |        4 |   0     |       0     |      0.01  |          0.111 |              0.007 |                  0.08  |          0.1   |       0.16  |           0.2   |
| Mediterranean Cliff, Scree, and Rock Vegetation        |        8 |   0.01  |       0     |      0     |          0     |              0.017 |                  0     |          0     |       0     |           0     |
| Mediterranean Grassland and Forb Meadow                |      132 |   0.225 |       0.369 |      0.069 |          0.23  |              0.065 |                  0.254 |          0.074 |       0.216 |           0.351 |
| Mediterranean Scrub                                    |      536 |   0.52  |       0.559 |      0.304 |          0.301 |              0.388 |                  0.38  |          0.087 |       0.487 |           0.467 |
| Temperate Flooded and Swamp Forest                     |      393 |   0.481 |       0.418 |      0.198 |          0.23  |              0.303 |                  0.447 |          0.194 |       0.41  |           0.425 |
| Temperate Grassland, Meadow, and Shrubland             |      310 |   0.125 |       0.164 |      0.026 |          0.048 |              0.04  |                  0.05  |          0.036 |       0.362 |           0.332 |
| Temperate and Boreal Bog and Fen                       |        6 |   0.014 |       0.034 |      0     |          0.017 |              0     |                  0.013 |          0.018 |       0     |           0     |
| Temperate and Boreal Freshwater Marsh                  |      132 |   0.164 |       0.186 |      0.054 |          0.118 |              0.097 |                  0.144 |          0.079 |       0.211 |           0.205 |
| Temperate and Boreal Salt Marsh                        |       53 |   0.2   |       0.112 |      0.098 |          0.078 |              0.113 |                  0.222 |          0.023 |       0.306 |           0.326 |
| Temperate and Boreal Scrub and Herb Coastal Vegetation |       82 |   0.203 |       0.317 |      0.071 |          0.234 |              0.1   |                  0.268 |          0.224 |       0.342 |           0.349 |
| Warm Semi-Desert Scrub and Grassland                   |       74 |   0.179 |       0.183 |      0.131 |          0.189 |              0.189 |                  0.168 |          0.115 |       0.378 |           0.361 |
| Warm Temperate Forest                                  |      820 |   0.492 |       0.576 |      0.276 |          0.319 |              0.204 |                  0.327 |          0.065 |       0.496 |           0.486 |

## vegbench_division

Per-target metric: **f1**; 21 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |          21 |  0.212 |     0 | 0.083 |    0.199 | 0.299 | 0.444 |                 16 |                 0.276 |
| forpt+loc            |          21 |  0.245 |     0 | 0.068 |    0.234 | 0.411 | 0.544 |                 16 |                 0.32  |
| lidr_std             |          21 |  0.086 |     0 | 0     |    0.043 | 0.147 | 0.219 |                 16 |                 0.113 |
| lidr_std+loc         |          21 |  0.169 |     0 | 0.069 |    0.16  | 0.222 | 0.306 |                 16 |                 0.212 |
| lidr_std_terrain     |          21 |  0.148 |     0 | 0.02  |    0.119 | 0.233 | 0.359 |                 16 |                 0.192 |
| lidr_std_terrain+loc |          21 |  0.213 |     0 | 0.057 |    0.199 | 0.346 | 0.439 |                 16 |                 0.271 |
| location_rff         |          21 |  0.115 |     0 | 0.023 |    0.076 | 0.153 | 0.269 |                 16 |                 0.142 |
| naip_clay            |          21 |  0.257 |     0 | 0.095 |    0.247 | 0.394 | 0.494 |                 16 |                 0.332 |
| naip_clay+loc        |          21 |  0.277 |     0 | 0.115 |    0.319 | 0.453 | 0.475 |                 16 |                 0.347 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                                                                                                                                     | lowest                                                                                                                                                                                                          |
|:---------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| forpt                | Western North America Cool Temperate Forest 0.58 (304); California Scrub 0.49 (492); North American Intermountain Basins Scrub Woodland 0.44 (106)                                                          | Vancouverian and Rocky Mountain Grassland and Shrubland 0.08 (184); North American Introduced Evergreen Broadleaf and Conifer Forest 0.08 (21); Western North American Freshwater Marsh 0.13 (120)              |
| forpt+loc            | Western North America Cool Temperate Forest 0.56 (304); Madrean Forest and Woodland 0.56 (793); California Scrub 0.54 (492)                                                                                 | Vancouverian and Rocky Mountain Grassland and Shrubland 0.07 (184); North American Introduced Evergreen Broadleaf and Conifer Forest 0.09 (21); Western North American Interior Alkali-Saline Wetland 0.15 (31) |
| lidr_std             | California Scrub 0.31 (492); Western North America Cool Temperate Forest 0.28 (304); Madrean Forest and Woodland 0.22 (793)                                                                                 | Vancouverian and Rocky Mountain Grassland and Shrubland 0.00 (184); Western North American Cool Semi-Desert Scrub and Grassland 0.00 (267); Western North American Interior Alkali-Saline Wetland 0.02 (31)     |
| lidr_std+loc         | Western North American Cool Semi-Desert Scrub and Grassland 0.49 (267); North American Intermountain Basins Scrub Woodland 0.34 (106); California Scrub 0.31 (492)                                          | Vancouverian and Rocky Mountain Grassland and Shrubland 0.06 (184); Western North American Interior Alkali-Saline Wetland 0.07 (31); Western North American Freshwater Marsh 0.10 (120)                         |
| lidr_std_terrain     | Western North America Cool Temperate Forest 0.41 (304); Western North American Cool Semi-Desert Scrub and Grassland 0.40 (267); California Scrub 0.36 (492)                                                 | Vancouverian and Rocky Mountain Grassland and Shrubland 0.00 (184); Western North American Interior Alkali-Saline Wetland 0.03 (31); California Grassland and Meadow 0.05 (124)                                 |
| lidr_std_terrain+loc | Western North American Cool Semi-Desert Scrub and Grassland 0.50 (267); Western North America Warm Temperate Flooded and Swamp Forest 0.49 (242); Temperate and Boreal Pacific Coastal Salt Marsh 0.44 (19) | Vancouverian and Rocky Mountain Grassland and Shrubland 0.05 (184); Western North American Interior Alkali-Saline Wetland 0.06 (31); Western North American Freshwater Marsh 0.11 (120)                         |
| location_rff         | Western North American Cool Semi-Desert Scrub and Grassland 0.41 (275); Temperate and Boreal Pacific Coastal Salt Marsh 0.40 (20); North American Intermountain Basins Scrub Woodland 0.27 (108)            | Western North American Interior Alkali-Saline Wetland 0.00 (33); Western North America Cool Temperate Forest 0.02 (320); Western North American Freshwater Marsh 0.03 (132)                                     |
| naip_clay            | Western North American Cool Semi-Desert Scrub and Grassland 0.54 (275); Western North America Cool Temperate Forest 0.50 (320); North American Intermountain Basins Scrub Woodland 0.49 (108)               | Western North American Interior Alkali-Saline Wetland 0.10 (33); North American Introduced Evergreen Broadleaf and Conifer Forest 0.10 (22); Western North American Freshwater Marsh 0.18 (132)                 |
| naip_clay+loc        | Temperate and Boreal Pacific Coastal Salt Marsh 0.57 (20); Western North American Cool Semi-Desert Scrub and Grassland 0.55 (275); North American Intermountain Basins Scrub Woodland 0.47 (108)            | Western North American Interior Alkali-Saline Wetland 0.00 (33); North American Introduced Evergreen Broadleaf and Conifer Forest 0.12 (22); Western North American Freshwater Marsh 0.15 (132)                 |

## vegbench_macrogroup

Per-target metric: **f1**; 38 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |          38 |  0.152 | 0     | 0.028 |    0.102 | 0.264 | 0.385 |                 32 |                 0.178 |
| forpt+loc            |          38 |  0.195 | 0     | 0.083 |    0.179 | 0.294 | 0.408 |                 32 |                 0.229 |
| lidr_std             |          38 |  0.07  | 0     | 0     |    0.012 | 0.109 | 0.17  |                 32 |                 0.083 |
| lidr_std+loc         |          38 |  0.138 | 0.016 | 0.047 |    0.115 | 0.198 | 0.238 |                 32 |                 0.157 |
| lidr_std_terrain     |          38 |  0.131 | 0     | 0.031 |    0.071 | 0.212 | 0.309 |                 32 |                 0.152 |
| lidr_std_terrain+loc |          38 |  0.162 | 0.015 | 0.053 |    0.134 | 0.237 | 0.351 |                 32 |                 0.187 |
| location_rff         |          38 |  0.09  | 0     | 0.021 |    0.064 | 0.132 | 0.2   |                 32 |                 0.095 |
| naip_clay            |          38 |  0.199 | 0     | 0.075 |    0.175 | 0.32  | 0.414 |                 32 |                 0.233 |
| naip_clay+loc        |          38 |  0.229 | 0     | 0.075 |    0.218 | 0.371 | 0.431 |                 32 |                 0.262 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                                                                                           | lowest                                                                                                                                                                     |
|:---------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| forpt                | Vancouverian Rainforest 0.53 (51); Intermountain Basins Pinyon-Juniper Woodland 0.42 (106); Californian-Vancouverian Montane and Foothill Forest 0.39 (170)       | Western North America Vernal Pool 0.00 (11); Western Cordilleran montane-boreal wet meadow 0.00 (12); Vancouverian Lowland Grassland and Shrubland 0.00 (42)               |
| forpt+loc            | Vancouverian Subalpine Forest 0.53 (69); Vancouverian Rainforest 0.49 (51); California Forest and Woodland 0.42 (793)                                             | Warm Interior Chaparral 0.00 (23); Warm Semi-Desert/Mediterranean Alkali-Saline Wetland 0.02 (20); Introduced North American Mediterranean woodland and forest 0.06 (21)   |
| lidr_std             | Vancouverian Rainforest 0.66 (51); California Chaparral 0.29 (266); Western North American Cool/Montane Sclerophyllous Evergreen Scrub 0.23 (83)                  | California Annual and Perennial Grassland 0.00 (124); Western North America Vernal Pool 0.00 (11); Western North America Tall Sage Shrubland and Steppe 0.00 (77)          |
| lidr_std+loc         | Vancouverian Rainforest 0.52 (51); North American Pacific Coastal Salt Marsh 0.44 (19); Vancouverian Subalpine Forest 0.33 (69)                                   | Cool Semi-Desert Alkali-Saline Wetlands 0.00 (11); Western North American Temperate Grassland and Meadow 0.03 (56); Warm Interior Chaparral 0.04 (23)                      |
| lidr_std_terrain     | Vancouverian Rainforest 0.65 (51); Western North American Cool/Montane Sclerophyllous Evergreen Scrub 0.38 (83); Vancouverian Subalpine Forest 0.38 (69)          | Western North American Temperate Grassland and Meadow 0.00 (56); Western North America Vernal Pool 0.00 (11); Vancouverian Lowland Grassland and Shrubland 0.00 (42)       |
| lidr_std_terrain+loc | Vancouverian Rainforest 0.52 (51); North American Pacific Coastal Salt Marsh 0.45 (19); Southwestern North American Riparian, Flooded and Swamp Forest 0.44 (242) | Cool Semi-Desert Alkali-Saline Wetlands 0.00 (11); Warm Interior Chaparral 0.03 (23); Western North American Temperate Grassland and Meadow 0.03 (56)                      |
| location_rff         | North American Pacific Coastal Salt Marsh 0.40 (20); Vancouverian Subalpine Forest 0.32 (76); Vancouverian Coastal Dune and Bluff 0.21 (82)                       | Western North American Temperate Grassland and Meadow 0.00 (58); California Chaparral 0.00 (290); California Coastal Scrub 0.00 (246)                                      |
| naip_clay            | Cool Semi-Desert Alkali-Saline Flats 0.52 (13); North American Pacific Coastal Salt Marsh 0.46 (20); Intermountain Basins Pinyon-Juniper Woodland 0.46 (108)      | Cool Semi-Desert Alkali-Saline Wetlands 0.00 (11); Western Cordilleran montane-boreal wet meadow 0.04 (13); Western North America Vernal Pool 0.05 (11)                    |
| naip_clay+loc        | Cool Semi-Desert Alkali-Saline Flats 0.56 (13); North American Pacific Coastal Salt Marsh 0.52 (20); Vancouverian Rainforest 0.45 (53)                            | Western Cordilleran montane-boreal wet meadow 0.00 (13); Cool Semi-Desert Alkali-Saline Wetlands 0.00 (11); Warm Semi-Desert/Mediterranean Alkali-Saline Wetland 0.00 (22) |

## vegbench_group

Per-target metric: **f1**; 73 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |          72 |  0.122 |     0 | 0     |    0.076 | 0.172 | 0.319 |                 53 |                 0.154 |
| forpt+loc            |          72 |  0.155 |     0 | 0.044 |    0.101 | 0.238 | 0.375 |                 53 |                 0.174 |
| lidr_std             |          72 |  0.04  |     0 | 0     |    0     | 0.043 | 0.113 |                 53 |                 0.049 |
| lidr_std+loc         |          72 |  0.096 |     0 | 0     |    0.055 | 0.156 | 0.247 |                 53 |                 0.11  |
| lidr_std_terrain     |          72 |  0.085 |     0 | 0     |    0.04  | 0.127 | 0.247 |                 53 |                 0.103 |
| lidr_std_terrain+loc |          72 |  0.134 |     0 | 0.038 |    0.088 | 0.223 | 0.329 |                 53 |                 0.151 |
| location_rff         |          73 |  0.052 |     0 | 0     |    0.021 | 0.057 | 0.181 |                 53 |                 0.053 |
| naip_clay            |          73 |  0.15  |     0 | 0     |    0.111 | 0.222 | 0.407 |                 53 |                 0.179 |
| naip_clay+loc        |          73 |  0.164 |     0 | 0.023 |    0.12  | 0.276 | 0.411 |                 53 |                 0.197 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                                                                                                               | lowest                                                                                                                                                                            |
|:---------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| forpt                | Vancouverian hypermaritime lowland rainforest 0.65 (51); Californian montane conifer forest 0.51 (104); Vancouverian evergreen broadleaf and mixed forest 0.49 (41)                   | Western cordilleran montane-boreal mesic wet meadow 0.00 (12); Mogollion Rim chaparral 0.00 (16); Mediterranean California naturalized annual and perennial grassland 0.00 (61)   |
| forpt+loc            | Great Basin cool semi-desert alkali basin group 0.56 (11); Californian evergreen coniferous forest and woodland 0.54 (274); Vancouverian hypermaritime lowland rainforest 0.48 (51)   | Southern Vancouverian montane deciduous scrub 0.00 (17); Northern Great Basin semi-desert grassland group 0.00 (13); Upland Vancouverian mixed woodland and forest 0.00 (25)      |
| lidr_std             | Vancouverian hypermaritime lowland rainforest 0.52 (51); Vancouverian evergreen broadleaf and mixed forest 0.32 (41); Californian evergreen coniferous forest and woodland 0.23 (274) | Arid West freshwater emergent marsh 0.00 (39); Vancouverian coastal riparian scrub 0.00 (30); Intermountain shallow/calcareous soil scrub 0.00 (46)                               |
| lidr_std+loc         | Vancouverian hypermaritime lowland rainforest 0.55 (51); Californian evergreen coniferous forest and woodland 0.49 (274); Great Basin cool semi-desert alkali basin group 0.41 (11)   | Western cordilleran montane-boreal mesic wet meadow 0.00 (12); Californian xeric chaparral 0.00 (92); Southern Vancouverian montane deciduous scrub 0.00 (17)                     |
| lidr_std_terrain     | Vancouverian hypermaritime lowland rainforest 0.57 (51); Western Cordilleran montane sclerophyll scrub 0.36 (48); Vancouverian evergreen broadleaf and mixed forest 0.34 (41)         | Vancouverian coastal deciduous scrub 0.00 (22); Shadscale-saltbush cool semi-desert scrub 0.00 (13); Southern Vancouverian montane deciduous scrub 0.00 (17)                      |
| lidr_std_terrain+loc | Vancouverian hypermaritime lowland rainforest 0.53 (51); Californian evergreen coniferous forest and woodland 0.53 (274); Great Basin cool semi-desert alkali basin group 0.47 (11)   | Mojavean upper desert scrub 0.00 (30); Southwestern North American alkali marsh/seep vegetation 0.00 (13); Californian pre-montane chaparral 0.00 (31)                            |
| location_rff         | Great Basin cool semi-desert alkali basin group 0.38 (11); Mojavean semi-desert wash scrub 0.26 (26); Californian evergreen coniferous forest and woodland 0.24 (286)                 | Arid West freshwater emergent marsh 0.00 (39); Western Cordilleran montane moist graminoid meadow 0.00 (32); Vancouverian riparian deciduous forest 0.00 (58)                     |
| naip_clay            | Temperate Pacific tidal salt and brackish meadow 0.55 (20); Shadscale-saltbush cool semi-desert scrub 0.51 (13); Western Great Basin montane conifer woodland 0.48 (108)              | Southern Vancouverian montane deciduous scrub 0.00 (19); Northern Great Basin semi-desert grassland group 0.00 (13); Vancouverian coastal deciduous scrub 0.00 (26)               |
| naip_clay+loc        | Shadscale-saltbush cool semi-desert scrub 0.56 (13); Californian evergreen coniferous forest and woodland 0.52 (286); Vancouverian hypermaritime lowland rainforest 0.49 (53)         | Western cordilleran montane-boreal mesic wet meadow 0.00 (13); Vancouverian coastal deciduous scrub 0.00 (26); Southwestern North American alkali marsh/seep vegetation 0.00 (15) |

## butterflies_occurrence

Per-target metric: **auroc**; 215 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |         214 |  0.529 | 0.25  | 0.443 |    0.534 | 0.643 | 0.725 |                 87 |                 0.555 |
| forpt+loc            |         214 |  0.736 | 0.503 | 0.595 |    0.717 | 0.933 | 0.986 |                 87 |                 0.655 |
| lidr_std             |         214 |  0.531 | 0.372 | 0.456 |    0.53  | 0.605 | 0.687 |                 87 |                 0.555 |
| lidr_std+loc         |         214 |  0.75  | 0.533 | 0.601 |    0.739 | 0.951 | 0.99  |                 87 |                 0.665 |
| lidr_std_terrain     |         214 |  0.585 | 0.377 | 0.494 |    0.588 | 0.658 | 0.815 |                 87 |                 0.593 |
| lidr_std_terrain+loc |         214 |  0.754 | 0.532 | 0.612 |    0.749 | 0.94  | 0.992 |                 87 |                 0.666 |
| location_rff         |         215 |  0.779 | 0.552 | 0.631 |    0.775 | 0.976 | 0.997 |                 87 |                 0.683 |
| naip_clay            |         215 |  0.725 | 0.498 | 0.612 |    0.703 | 0.867 | 0.98  |                 87 |                 0.673 |
| naip_clay+loc        |         215 |  0.79  | 0.583 | 0.657 |    0.798 | 0.959 | 0.995 |                 87 |                 0.711 |

Highest and lowest auroc per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                           | lowest                                                                                      |
|:---------------------|:--------------------------------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------|
| forpt                | Celastrina ladon 0.78 (30); Poanes zabulon 0.78 (25); Boloria sp. 0.74 (15)                       | Satyrium liparops 0.31 (10); Satyrium titus 0.35 (13); Pontia protodice 0.38 (12)           |
| forpt+loc            | Colias eurytheme/philodice 0.97 (10); Celastrina ladon 0.96 (30); None Seen This Day 0.95 (11)    | Danaus plexippus 0.42 (102); Satyrium liparops 0.44 (10); Pierinae sp. 0.47 (29)            |
| lidr_std             | Celastrina ladon 0.76 (30); Poanes zabulon 0.75 (25); Papilio glaucus | Papilio glaucus 0.71 (10) | Satyrium liparops 0.38 (10); Colias eurytheme/philodice 0.40 (10); Satyrium titus 0.40 (13) |
| lidr_std+loc         | Colias eurytheme/philodice 0.96 (10); None Seen This Day 0.96 (11); Poanes zabulon 0.94 (25)      | Erynnis sp. 0.41 (20); Satyrodes appalachia 0.48 (26); Satyrium titus 0.49 (13)             |
| lidr_std_terrain     | Celastrina ladon 0.81 (30); Poanes zabulon 0.79 (25); Eurema lisa 0.78 (13)                       | Phyciodes sp. 0.31 (11); Satyrium liparops 0.39 (10); Satyrium titus 0.40 (13)              |
| lidr_std_terrain+loc | Colias eurytheme/philodice 0.96 (10); None Seen This Day 0.95 (11); Celastrina ladon 0.94 (30)    | Erynnis sp. 0.43 (20); Satyrium liparops 0.49 (10); Danaus plexippus 0.49 (102)             |
| location_rff         | None Seen This Day 0.98 (11); Colias eurytheme/philodice 0.97 (10); Celastrina ladon 0.97 (30)    | Erynnis sp. 0.43 (20); Satyrodes appalachia 0.46 (26); Danaus plexippus 0.47 (102)          |
| naip_clay            | Celastrina ladon 0.96 (30); Boloria sp. 0.87 (15); Pontia protodice 0.86 (12)                     | Pierinae sp. 0.48 (29); Euphyes vestris 0.49 (35); Coenonympha tullia 0.50 (14)             |
| naip_clay+loc        | Celastrina ladon 0.98 (30); Colias eurytheme/philodice 0.98 (10); Battus philenor 0.92 (16)       | Erynnis sp. 0.46 (20); Pierinae sp. 0.51 (29); Asterocampa clyton 0.57 (15)                 |

## snapshot_usa_occurrence

Per-target metric: **auroc**; 150 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |         148 |  0.655 | 0.384 | 0.556 |    0.649 | 0.798 | 0.935 |                 69 |                 0.679 |
| forpt+loc            |         148 |  0.692 | 0.368 | 0.577 |    0.687 | 0.886 | 0.959 |                 69 |                 0.74  |
| lidr_std             |         148 |  0.696 | 0.424 | 0.572 |    0.71  | 0.868 | 0.941 |                 69 |                 0.697 |
| lidr_std+loc         |         148 |  0.761 | 0.468 | 0.629 |    0.828 | 0.94  | 0.971 |                 69 |                 0.779 |
| lidr_std_terrain     |         148 |  0.725 | 0.481 | 0.605 |    0.722 | 0.899 | 0.96  |                 69 |                 0.731 |
| lidr_std_terrain+loc |         148 |  0.756 | 0.483 | 0.628 |    0.801 | 0.933 | 0.973 |                 69 |                 0.781 |
| location_rff         |         150 |  0.746 | 0.482 | 0.603 |    0.778 | 0.936 | 0.979 |                 69 |                 0.768 |
| naip_clay            |         150 |  0.694 | 0.46  | 0.573 |    0.694 | 0.873 | 0.952 |                 69 |                 0.726 |
| naip_clay+loc        |         150 |  0.72  | 0.428 | 0.591 |    0.726 | 0.899 | 0.979 |                 69 |                 0.762 |

Highest and lowest auroc per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                         | lowest                                                                                    |
|:---------------------|:------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------|
| forpt                | Sciurus_griseus 0.98 (17); Ammospermophilus_harrisii 0.97 (12); Corvus_corax 0.94 (38)          | Buteo_jamaicensis 0.38 (12); Quiscalus_quiscula 0.39 (31); Cathartes_aura 0.40 (16)       |
| forpt+loc            | Canis_lupus 0.99 (18); Sylvilagus_audubonii 0.98 (50); Sciurus_griseus 0.97 (17)                | Buteo_jamaicensis 0.37 (12); Baeolophus_bicolor 0.41 (13); Phasianus_colchicus 0.49 (33)  |
| lidr_std             | Pecari_tajacu 0.97 (44); Geococcyx_californianus 0.97 (63); Ammospermophilus_harrisii 0.97 (12) | Buteo_jamaicensis 0.41 (12); Strix_varia 0.44 (13); Canis_lupus 0.46 (18)                 |
| lidr_std+loc         | Canis_lupus 0.99 (18); Lepus_townsendii 0.97 (25); Sciurus_griseus 0.97 (17)                    | Buteo_jamaicensis 0.34 (12); Castor_canadensis 0.41 (12); Ardea_herodias 0.52 (19)        |
| lidr_std_terrain     | Lepus_townsendii 0.97 (25); Ammospermophilus_harrisii 0.97 (12); Pecari_tajacu 0.96 (44)        | Buteo_jamaicensis 0.37 (12); Strix_varia 0.42 (13); Peromyscus_leucopus 0.50 (15)         |
| lidr_std_terrain+loc | Canis_lupus 0.99 (18); Lepus_townsendii 0.97 (25); Sciurus_griseus 0.97 (17)                    | Buteo_jamaicensis 0.37 (12); Canis_latrans 0.52 (793); Castor_canadensis 0.53 (12)        |
| location_rff         | Ammospermophilus_leucurus 1.00 (32); Canis_lupus 0.99 (18); Dipodomys_merriami 0.99 (25)        | Buteo_jamaicensis 0.35 (12); Castor_canadensis 0.42 (13); Hylatomus_pileatus 0.46 (13)    |
| naip_clay            | Pecari_tajacu 0.97 (47); Antilocapra_americana 0.96 (33); Falco_sparverius 0.95 (12)            | Corvus_brachyrhynchos 0.41 (27); Lontra_canadensis 0.42 (21); Vulpes_macrotis 0.48 (31)   |
| naip_clay+loc        | Pecari_tajacu 0.98 (47); Otospermophilus_variegatus 0.98 (19); Canis_lupus 0.98 (18)            | Lontra_canadensis 0.42 (21); Buteo_jamaicensis 0.48 (12); Corvus_brachyrhynchos 0.52 (27) |

## satbird_winter_occupancy

Per-target metric: **auroc**; 587 targets.

| model                |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:---------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| forpt                |         584 |  0.791 | 0.664 | 0.731 |    0.815 | 0.865 | 0.908 |                501 |                 0.802 |
| forpt+loc            |         584 |  0.906 | 0.778 | 0.864 |    0.94  | 0.978 | 0.994 |                501 |                 0.914 |
| lidr_std             |         584 |  0.724 | 0.603 | 0.664 |    0.721 | 0.794 | 0.865 |                501 |                 0.727 |
| lidr_std+loc         |         584 |  0.907 | 0.775 | 0.864 |    0.943 | 0.979 | 0.994 |                501 |                 0.913 |
| lidr_std_terrain     |         584 |  0.808 | 0.671 | 0.737 |    0.822 | 0.89  | 0.941 |                501 |                 0.813 |
| lidr_std_terrain+loc |         584 |  0.911 | 0.785 | 0.875 |    0.947 | 0.981 | 0.994 |                501 |                 0.917 |
| location_rff         |         587 |  0.893 | 0.733 | 0.845 |    0.932 | 0.976 | 0.992 |                505 |                 0.899 |
| naip_clay            |         587 |  0.912 | 0.82  | 0.87  |    0.935 | 0.971 | 0.988 |                505 |                 0.915 |
| naip_clay+loc        |         587 |  0.93  | 0.848 | 0.899 |    0.957 | 0.984 | 0.996 |                505 |                 0.935 |

Highest and lowest auroc per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model                | highest                                                                                          | lowest                                                                                        |
|:---------------------|:-------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------|
| forpt                | Patagioenas_leucocephala 0.99 (11); Piranga_flava 0.97 (26); Brachyramphus_marmoratus 0.97 (12)  | Tympanuchus_phasianellus 0.48 (52); Spiza_americana 0.50 (15); Accipiter_striatus 0.56 (2034) |
| forpt+loc            | Patagioenas_leucocephala 1.00 (11); Peucaea_carpalis 1.00 (45); Junco_phaeonotus 1.00 (35)       | Accipiter_striatus 0.59 (2034); Bubo_virginianus 0.62 (1587); Accipiter_cooperii 0.64 (2865)  |
| lidr_std             | Patagioenas_leucocephala 0.99 (11); Trogon_elegans 0.97 (15); Brachyramphus_marmoratus 0.95 (12) | Buteo_lineatus 0.50 (2763); Leiothlypis_peregrina 0.51 (28); Cathartes_aura 0.52 (3091)       |
| lidr_std+loc         | Peucaea_carpalis 1.00 (45); Patagioenas_leucocephala 1.00 (11); Poecile_sclateri 1.00 (15)       | Accipiter_striatus 0.60 (2034); Bubo_virginianus 0.60 (1587); Columba_livia 0.62 (2435)       |
| lidr_std_terrain     | Patagioenas_leucocephala 0.99 (11); Poecile_sclateri 0.99 (15); Megascops_trichopsis 0.99 (10)   | Bubo_virginianus 0.54 (1587); Hylocichla_mustelina 0.54 (13); Accipiter_striatus 0.55 (2034)  |
| lidr_std_terrain+loc | Poecile_sclateri 1.00 (15); Peucaea_carpalis 1.00 (45); Patagioenas_leucocephala 1.00 (11)       | Accipiter_striatus 0.60 (2034); Bubo_virginianus 0.61 (1587); Accipiter_cooperii 0.65 (2865)  |
| location_rff         | Pitangus_sulphuratus 1.00 (92); Icterus_pectoralis 1.00 (12); Patagioenas_leucocephala 1.00 (12) | Columba_livia 0.56 (2562); Accipiter_striatus 0.59 (2142); Bubo_virginianus 0.59 (1668)       |
| naip_clay            | Dryobates_arizonae 1.00 (38); Icterus_pectoralis 1.00 (12); Junco_phaeonotus 1.00 (38)           | Accipiter_striatus 0.64 (2142); Accipiter_cooperii 0.66 (3027); Spiza_americana 0.67 (15)     |
| naip_clay+loc        | Patagioenas_leucocephala 1.00 (12); Junco_phaeonotus 1.00 (38); Poecile_sclateri 1.00 (17)       | Accipiter_striatus 0.64 (2142); Accipiter_cooperii 0.67 (3027); Bubo_virginianus 0.69 (1668)  |

## blm_aim

Per-target metric: **r2**; 8 targets.

| target                |   n_test | group     |   forpt |   forpt+loc |   lidr_std |   lidr_std+loc |   lidr_std_terrain |   lidr_std_terrain+loc |   location_rff |   naip_clay |   naip_clay+loc |
|:----------------------|---------:|:----------|--------:|------------:|-----------:|---------------:|-------------------:|-----------------------:|---------------:|------------:|----------------:|
| AH_SagebrushCover_pct |     4949 | cover_gap |   0.152 |       0.321 |      0.053 |          0.266 |              0.246 |                  0.318 |          0.245 |       0.528 |           0.542 |
| AH_ShrubCover_pct     |     4949 | cover_gap |   0.169 |       0.292 |      0.046 |          0.214 |              0.192 |                  0.275 |          0.161 |       0.501 |           0.512 |
| GapCover_101_plus_pct |     4493 | cover_gap |   0.063 |       0.366 |      0.029 |          0.362 |              0.18  |                  0.433 |          0.369 |       0.457 |           0.485 |
| TotalFoliarCover_pct  |     4949 | cover_gap |   0.086 |       0.398 |      0.038 |          0.381 |              0.125 |                  0.427 |          0.378 |       0.506 |           0.55  |
| Hgt_Herbaceous_Avg_cm |     4851 | height    |   0.019 |       0.202 |      0.017 |          0.22  |              0.068 |                  0.257 |          0.224 |       0.245 |           0.28  |
| Hgt_Shrub_Avg_cm      |     4335 | height    |   0.182 |       0.252 |      0.129 |          0.226 |              0.175 |                  0.234 |          0.169 |       0.264 |           0.285 |
| Hgt_Woody_Avg_cm      |     4557 | height    |   0.547 |       0.554 |      0.553 |          0.563 |              0.558 |                  0.565 |          0.122 |       0.401 |           0.413 |
| NumSpp_Total_n        |     4949 | richness  |   0.17  |       0.254 |      0.047 |          0.196 |              0.139 |                  0.302 |          0.145 |       0.22  |           0.278 |

## ofo_trees

Per-target metric: **r2**; 8 targets.

| target                    |   n_test | group        |   forpt |   forpt+loc |   lidr_std |   lidr_std+loc |   lidr_std_terrain |   lidr_std_terrain+loc |   location_rff |   naip_clay |   naip_clay+loc |
|:--------------------------|---------:|:-------------|--------:|------------:|-----------:|---------------:|-------------------:|-----------------------:|---------------:|------------:|----------------:|
| conifer_ba_m2ha           |       22 | basal_area   |   0.102 |       0.222 |      0.568 |          0.061 |              0.81  |                  0.15  |          0.064 |      -0.027 |           0.135 |
| hardwood_ba_m2ha          |       22 | basal_area   |   0.698 |       0.606 |      0.759 |          0.542 |              0.728 |                  0.65  |          0.117 |      -0.001 |           0.056 |
| live_ba_m2ha              |       22 | basal_area   |  -0.24  |      -0.129 |      0.515 |          0.053 |              0.772 |                  0.025 |         -0.537 |      -0.268 |          -0.116 |
| snag_ba_m2ha              |       22 | basal_area   |  -0.447 |      -0.02  |      0.005 |         -1.094 |              0.253 |                 -0.752 |         -0.263 |      -0.992 |          -1.036 |
| top_height_m              |       22 | height       |   0.349 |       0.498 |      0.736 |          0.604 |              0.77  |                  0.697 |         -1.848 |      -0.45  |          -0.344 |
| large_tree_density_per_ha |       22 | size_density |   0.688 |       0.317 |      0.459 |          0.667 |              0.489 |                  0.659 |         -0.028 |       0.06  |           0.365 |
| live_tree_density_per_ha  |       22 | size_density |   0.309 |       0.37  |      0.394 |         -0.069 |              0.415 |                 -0.026 |         -0.386 |      -0.336 |          -0.399 |
| qmd_cm                    |       22 | size_density |   0.672 |       0.515 |      0.69  |          0.762 |              0.64  |                  0.774 |         -0.112 |       0.272 |           0.383 |
