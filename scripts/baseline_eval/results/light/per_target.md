# Per-target results

**Light probe** (one fit per task at a fixed l2, all classes, features only); not final numbers. Test rows of the spatial hold-out, all-classes scenario (min_count 1). Multiclass: one-vs-rest F1 per class; multilabel: AUROC per species; regression: R2 per target. `n_test` = positive (or, for regression, all) test rows. Task-level scores: `summary.md`.

## nlcd

Per-target metric: **f1**; 15 targets.

| target                       |   n_test |   alphaearth_center |   forpt |   lidr_std |   lidr_std_terrain |   location_rff |   naip_clay |
|:-----------------------------|---------:|--------------------:|--------:|-----------:|-------------------:|---------------:|------------:|
| Barren Land                  |        8 |               0.414 |   0     |      0.105 |              0.174 |          0.069 |       0.5   |
| Cultivated Crops             |       46 |               0.768 |   0.353 |      0.491 |              0.514 |          0.233 |       0.769 |
| Deciduous Forest             |       29 |               0.542 |   0.241 |      0.5   |              0.456 |          0.239 |       0.345 |
| Developed, High Intensity    |       11 |               0.636 |   0     |      0.25  |              0.211 |          0.083 |       0.444 |
| Developed, Low Intensity     |       19 |               0.364 |   0.067 |      0.077 |              0.069 |          0.138 |       0.071 |
| Developed, Medium Intensity  |       20 |               0.545 |   0.258 |      0.37  |              0.444 |          0.261 |       0.303 |
| Developed, Open Space        |       40 |               0.568 |   0.132 |      0.038 |              0.111 |          0.129 |       0.366 |
| Emergent Herbaceous Wetlands |       31 |               0.618 |   0.24  |      0.215 |              0.261 |          0.12  |       0.549 |
| Evergreen Forest             |       53 |               0.782 |   0.536 |      0.421 |              0.549 |          0.308 |       0.574 |
| Grassland/Herbaceous         |       57 |               0.696 |   0.295 |      0.306 |              0.422 |          0.374 |       0.582 |
| Mixed Forest                 |       27 |               0.304 |   0.4   |      0.245 |              0.391 |          0.053 |       0.367 |
| Open Water                   |       19 |               0.757 |   0.211 |      0.324 |              0.353 |          0.053 |       0.611 |
| Pasture/Hay                  |       24 |               0.423 |   0.138 |      0.122 |              0.131 |          0.182 |       0.356 |
| Shrub/Scrub                  |       46 |               0.575 |   0.36  |      0.176 |              0.233 |          0.264 |       0.571 |
| Woody Wetlands               |       18 |               0.545 |   0.424 |      0.238 |              0.316 |          0.213 |       0.421 |

## lfrdb_ecosys

Per-target metric: **f1**; 112 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |         112 |  0.167 |     0 |     0 |    0.071 | 0.304 | 0.463 |                 50 |                 0.231 |
| forpt             |         109 |  0.078 |     0 |     0 |    0     | 0.125 | 0.267 |                 45 |                 0.125 |
| lidr_std          |         109 |  0.03  |     0 |     0 |    0     | 0.012 | 0.101 |                 45 |                 0.056 |
| lidr_std_terrain  |         109 |  0.053 |     0 |     0 |    0     | 0.069 | 0.188 |                 45 |                 0.095 |
| location_rff      |         112 |  0.053 |     0 |     0 |    0     | 0.041 | 0.198 |                 50 |                 0.055 |
| naip_clay         |          96 |  0.105 |     0 |     0 |    0     | 0.14  | 0.362 |                 50 |                 0.154 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                                                                                                                    | lowest                                                                                                                                                                                                                 |
|:------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| alphaearth_center | Temperate Pacific Tidal Salt and Brackish Marsh 0.71 (64); Southeastern Ruderal Grassland & Shrubland 0.67 (87); California Coastal Redwood Forest 0.64 (89)                               | California Lower Montane Blue Oak-Foothill Pine Woodland and Savanna 0.00 (10); Inter-Mountain Basins Mixed Salt Desert Scrub 0.00 (89); Great Basin & Intermountain Introduced Annual and Biennial Forbland 0.00 (13) |
| forpt             | California Coastal Redwood Forest 0.47 (86); Central Interior Highlands Calcareous Glade and Barrens 0.37 (24); Ozark-Ouachita Dry-Mesic Oak Forest 0.31 (68)                              | California Annual Grassland 0.00 (12); California Northern Coastal Grassland 0.00 (11); Inter-Mountain Basins Montane Sagebrush Steppe 0.00 (40)                                                                       |
| lidr_std          | California Coastal Redwood Forest 0.46 (86); Laurentian-Acadian Northern Hardwood Forest 0.27 (36); North Pacific Oak Woodland 0.25 (14)                                                   | California Annual Grassland 0.00 (12); California Mesic Chaparral 0.00 (36); California Ruderal Grassland, Meadow & Scrub 0.00 (91)                                                                                    |
| lidr_std_terrain  | California Coastal Redwood Forest 0.46 (86); Ozark-Ouachita Shortleaf Pine-Oak Forest and Woodland 0.40 (13); Laurentian-Acadian Northern Hardwood Forest 0.31 (36)                        | California Annual Grassland 0.00 (12); California Coastal Live Oak Woodland and Savanna 0.00 (40); California Ruderal Grassland, Meadow & Scrub 0.00 (91)                                                              |
| location_rff      | Temperate Pacific Tidal Salt and Brackish Marsh 0.49 (64); Southeastern Ruderal Grassland & Shrubland 0.35 (87); Atlantic Coastal Plain Streamhead Seepage Swamp-Pocosin-Baygall 0.29 (12) | California Annual Grassland 0.00 (12); California Mesic Chaparral 0.00 (41); California Lower Montane Blue Oak-Foothill Pine Woodland and Savanna 0.00 (10)                                                            |
| naip_clay         | Temperate Pacific Tidal Salt and Brackish Marsh 0.75 (64); Southeastern Ruderal Grassland & Shrubland 0.57 (87); Ozark-Ouachita Dry-Mesic Oak Forest 0.54 (68)                             | California Annual Grassland 0.00 (12); California Lower Montane Blue Oak-Foothill Pine Woodland and Savanna 0.00 (10); Inter-Mountain Basins Mixed Salt Desert Scrub 0.00 (89)                                         |

## lfrdb_nvc_group

Per-target metric: **f1**; 114 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |         114 |  0.148 |     0 |     0 |    0.063 | 0.221 | 0.401 |                 56 |                 0.192 |
| forpt             |         111 |  0.08  |     0 |     0 |    0     | 0.131 | 0.233 |                 49 |                 0.113 |
| lidr_std          |         111 |  0.027 |     0 |     0 |    0     | 0     | 0.092 |                 49 |                 0.042 |
| lidr_std_terrain  |         111 |  0.042 |     0 |     0 |    0     | 0.048 | 0.148 |                 49 |                 0.062 |
| location_rff      |         114 |  0.063 |     0 |     0 |    0     | 0.047 | 0.202 |                 56 |                 0.068 |
| naip_clay         |         100 |  0.097 |     0 |     0 |    0     | 0.147 | 0.325 |                 56 |                 0.121 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                                                                                                           | lowest                                                                                                                                                       |
|:------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------|
| alphaearth_center | Temperate Pacific Tidal Salt & Brackish Marsh 0.75 (65); Southern Great Plains Tallgrass Prairie 0.69 (16); Southeastern Ruderal Grassland & Shrubland 0.62 (83)                  | California Broadleaf Forest & Woodland 0.00 (100); California Ruderal Scrub 0.00 (43); California North Coastal & Mesic Scrub 0.00 (48)                      |
| forpt             | California Coastal Redwood Forest 0.46 (79); Central & Southern California Coastal Sage Scrub 0.37 (145); Chinkapin Oak-Shumard Oak-Blue Ash Alkaline Forest 0.29 (49)            | Appalachian & Interior Mesic Forest 0.00 (28); Intermountain Shadscale - Saltbush Scrub 0.00 (69); Mesic Longleaf Pine Flatwoods-Spodosol Woodland 0.00 (11) |
| lidr_std          | California Coastal Redwood Forest 0.42 (79); Cascadian Oregon White Oak - Conifer Forest & Woodland 0.31 (27); Northern & Central Native Ruderal Flooded & Swamp Forest 0.21 (18) | Appalachian & Interior Mesic Forest 0.00 (28); California Conifer Forest & Woodland 0.00 (37); California Mesic & Pre-montane Chaparral 0.00 (36)            |
| lidr_std_terrain  | California Coastal Redwood Forest 0.46 (79); Cascadian Oregon White Oak - Conifer Forest & Woodland 0.30 (27); Northern & Central Native Ruderal Flooded & Swamp Forest 0.26 (18) | Appalachian & Interior Mesic Forest 0.00 (28); California Annual Grassland 0.00 (12); California Broadleaf Forest & Woodland 0.00 (100)                      |
| location_rff      | Temperate Pacific Tidal Salt & Brackish Marsh 0.59 (65); Southern Great Plains Tallgrass Prairie 0.52 (16); North-Central Oak - Hickory Forest & Woodland 0.43 (31)               | Appalachian Oak / Chestnut Forest 0.00 (73); California Annual Grassland 0.00 (12); California Broadleaf Forest & Woodland 0.00 (100)                        |
| naip_clay         | Temperate Pacific Tidal Salt & Brackish Marsh 0.76 (65); Live Oak - Hickory - Palmetto Forest 0.52 (16); Southeastern Ruderal Grassland & Shrubland 0.51 (83)                     | Appalachian & Interior Mesic Forest 0.00 (28); Appalachian Oak / Chestnut Forest 0.00 (73); California Annual Grassland 0.00 (12)                            |

## nps_vmi_macrogroup

Per-target metric: **f1**; 57 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |          57 |  0.281 |     0 | 0.071 |    0.231 | 0.444 | 0.624 |                 39 |                 0.321 |
| forpt             |          55 |  0.161 |     0 | 0     |    0.127 | 0.238 | 0.395 |                 39 |                 0.204 |
| lidr_std          |          55 |  0.075 |     0 | 0     |    0.033 | 0.098 | 0.193 |                 39 |                 0.092 |
| lidr_std_terrain  |          55 |  0.154 |     0 | 0.017 |    0.114 | 0.215 | 0.35  |                 39 |                 0.176 |
| location_rff      |          57 |  0.127 |     0 | 0     |    0     | 0.165 | 0.355 |                 39 |                 0.157 |
| naip_clay         |          57 |  0.222 |     0 | 0     |    0.161 | 0.434 | 0.54  |                 39 |                 0.251 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                                                                                                             | lowest                                                                                                                                                                                        |
|:------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| alphaearth_center | Madrean Foothills Evergreen Woodland 0.91 (58); Chihuahuan Semi-desert Grassland 0.89 (51); Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.80 (17)                  | Atlantic & Gulf Coastal Tidal Freshwater Marsh 0.00 (10); Central Lowlands Tallgrass Prairie 0.00 (31); Central Midwest Oak Forest, Woodland & Savanna 0.00 (30)                              |
| forpt             | Madrean Foothills Evergreen Woodland 0.60 (53); Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.59 (17); Southeastern Coastal Plain Evergreen Oak Forest 0.54 (257)  | Atlantic & Gulf Coastal Tidal Freshwater Marsh 0.00 (10); Central Lowlands Tallgrass Prairie 0.00 (26); Central Midwest Oak Forest, Woodland & Savanna 0.00 (17)                              |
| lidr_std          | Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.40 (17); Eastern North American Ruderal Flooded Forest & Swamp 0.33 (15); Chihuahuan Semi-desert Grassland 0.30 (47) | Central Midwest Oak Forest, Woodland & Savanna 0.00 (17); Eastern Ruderal Grassland & Shrubland 0.00 (54); Eastern North American-Great Plains Shallow Water Wetland 0.00 (10)                |
| lidr_std_terrain  | Madrean Foothills Evergreen Woodland 0.88 (53); Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.67 (17); Great Plains Floodplain Forest 0.43 (104)                   | Central Midwest Oak Forest, Woodland & Savanna 0.00 (17); Eastern North American Marsh, Wet Meadow & Shrubland 0.00 (28); Eastern North American-Great Plains Shallow Water Wetland 0.00 (10) |
| location_rff      | Warm Desert Lowland Freshwater Marsh, Wet Meadow & Shrubland 0.94 (17); Madrean Foothills Evergreen Woodland 0.73 (58); Chihuahuan Semi-desert Grassland 0.65 (51)                  | Atlantic & Gulf Coastal Tidal Freshwater Marsh 0.00 (10); Central Interior Oak - Pine Forest & Woodland 0.00 (64); Central Midwest Mesic Forest 0.00 (49)                                     |
| naip_clay         | Madrean Foothills Evergreen Woodland 0.87 (58); Chihuahuan Semi-desert Grassland 0.78 (51); Longleaf Pine Woodland 0.55 (155)                                                       | Central Midwest Mesic Forest 0.00 (49); Central Lowlands Tallgrass Prairie 0.00 (31); Eastern North American-Great Plains Shallow Water Wetland 0.00 (11)                                     |

## nps_vmi_group

Per-target metric: **f1**; 96 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |          96 |  0.256 |     0 |     0 |    0.203 | 0.413 | 0.594 |                 52 |                 0.316 |
| forpt             |          94 |  0.119 |     0 |     0 |    0.058 | 0.195 | 0.304 |                 51 |                 0.153 |
| lidr_std          |          94 |  0.067 |     0 |     0 |    0     | 0.083 | 0.177 |                 51 |                 0.082 |
| lidr_std_terrain  |          94 |  0.107 |     0 |     0 |    0.035 | 0.163 | 0.249 |                 51 |                 0.137 |
| location_rff      |          96 |  0.072 |     0 |     0 |    0     | 0.049 | 0.273 |                 52 |                 0.118 |
| naip_clay         |          96 |  0.184 |     0 |     0 |    0.114 | 0.256 | 0.48  |                 52 |                 0.23  |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                                                                                           | lowest                                                                                                                                                            |
|:------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| alphaearth_center | Chihuahuan Semi-desert Lowland Grassland 0.93 (15); Madrean Pinyon - Juniper Woodland 0.89 (47); Chihuahuan Desert Foothill-Piedmont Grassland 0.85 (19)          | Central Tallgrass Prairie 0.00 (31); North Atlantic Salt Marsh 0.00 (12); Midwest Woodland & Savanna 0.00 (28)                                                    |
| forpt             | Warm Desert Riparian Low Bosque & Shrubland 0.60 (17); Madrean Pinyon - Juniper Woodland 0.49 (44); Great Plains Cottonwood - Willow Floodplain Forest 0.47 (104) | Chihuahuan Semi-desert Lowland Grassland 0.00 (15); Central Tallgrass Prairie 0.00 (26); Eastern Freshwater Marsh 0.00 (11)                                       |
| lidr_std          | Madrean Pinyon - Juniper Woodland 0.56 (44); Warm Desert Riparian Low Bosque & Shrubland 0.52 (17); Eastern Ruderal Flooded Forest & Swamp 0.42 (15)              | Central Appalachian-Northeast Oak Forest & Woodland 0.00 (19); Eastern Freshwater Aquatic Vegetation 0.00 (10); Eastern Freshwater Marsh 0.00 (11)                |
| lidr_std_terrain  | Madrean Pinyon - Juniper Woodland 0.88 (44); Warm Desert Riparian Low Bosque & Shrubland 0.80 (17); Chihuahuan Desert Foothill-Piedmont Grassland 0.74 (17)       | Eastern Freshwater Marsh 0.00 (11); Eastern Riverine Sand-Gravel Bar 0.00 (31); Eastern Freshwater Aquatic Vegetation 0.00 (10)                                   |
| location_rff      | Chihuahuan Gypsophilous Grassland & Desert Scrub 0.89 (17); Madrean Pinyon - Juniper Woodland 0.81 (47); Warm Desert Riparian Low Bosque & Shrubland 0.58 (17)    | Atlantic & Gulf Coastal Interdunal Swale 0.00 (135); Central Appalachian-Northeast Oak Forest & Woodland 0.00 (21); Central Tallgrass Prairie 0.00 (31)           |
| naip_clay         | Madrean Pinyon - Juniper Woodland 0.90 (47); Chihuahuan Gypsophilous Grassland & Desert Scrub 0.88 (17); Chihuahuan Desert Foothill-Piedmont Grassland 0.77 (19)  | Eastern Freshwater Aquatic Vegetation 0.00 (11); North-Central Beech - Maple - Basswood Forest 0.00 (49); Midwest Wet Prairie, Wet Meadow & Shrub Swamp 0.00 (16) |

## vegbench_formation

Per-target metric: **f1**; 16 targets.

| target                                                 |   n_test |   alphaearth_center |   forpt |   lidr_std |   lidr_std_terrain |   location_rff |   naip_clay |
|:-------------------------------------------------------|---------:|--------------------:|--------:|-----------:|-------------------:|---------------:|------------:|
| Alpine Scrub, Forb Meadow, and Grassland               |        1 |               0     |   0     |      0     |              0     |          0     |       0     |
| Benthic Macroalgae Saltwater Vegetation                |        1 |               0     |   0     |      0     |              0     |          0     |       0     |
| Cool Semi-Desert Scrub and Grassland                   |      275 |               0.55  |   0.299 |      0.007 |              0.402 |          0.426 |       0.522 |
| Cool Temperate Forest                                  |      450 |               0.587 |   0.579 |      0.25  |              0.406 |          0.013 |       0.515 |
| Freshwater Aquatic Vegetation                          |        4 |               0.129 |   0     |      0.01  |              0.007 |          0.1   |       0.16  |
| Mediterranean Cliff, Scree, and Rock Vegetation        |        8 |               0.084 |   0.01  |      0     |              0.017 |          0     |       0     |
| Mediterranean Grassland and Forb Meadow                |      132 |               0.484 |   0.225 |      0.069 |              0.065 |          0.074 |       0.216 |
| Mediterranean Scrub                                    |      536 |               0.55  |   0.52  |      0.304 |              0.388 |          0.087 |       0.487 |
| Temperate Flooded and Swamp Forest                     |      393 |               0.577 |   0.481 |      0.198 |              0.303 |          0.194 |       0.41  |
| Temperate Grassland, Meadow, and Shrubland             |      310 |               0.247 |   0.125 |      0.026 |              0.04  |          0.036 |       0.362 |
| Temperate and Boreal Bog and Fen                       |        6 |               0.02  |   0.014 |      0     |              0     |          0.018 |       0     |
| Temperate and Boreal Freshwater Marsh                  |      132 |               0.25  |   0.164 |      0.054 |              0.097 |          0.079 |       0.211 |
| Temperate and Boreal Salt Marsh                        |       53 |               0.373 |   0.2   |      0.098 |              0.113 |          0.023 |       0.306 |
| Temperate and Boreal Scrub and Herb Coastal Vegetation |       82 |               0.393 |   0.203 |      0.071 |              0.1   |          0.224 |       0.342 |
| Warm Semi-Desert Scrub and Grassland                   |       74 |               0.359 |   0.179 |      0.131 |              0.189 |          0.115 |       0.378 |
| Warm Temperate Forest                                  |      820 |               0.516 |   0.492 |      0.276 |              0.204 |          0.065 |       0.496 |

## vegbench_division

Per-target metric: **f1**; 21 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |          21 |  0.325 | 0.034 | 0.144 |    0.411 | 0.504 | 0.564 |                 16 |                 0.408 |
| forpt             |          21 |  0.212 | 0     | 0.083 |    0.199 | 0.299 | 0.444 |                 16 |                 0.276 |
| lidr_std          |          21 |  0.086 | 0     | 0     |    0.043 | 0.147 | 0.219 |                 16 |                 0.113 |
| lidr_std_terrain  |          21 |  0.148 | 0     | 0.02  |    0.119 | 0.233 | 0.359 |                 16 |                 0.192 |
| location_rff      |          21 |  0.115 | 0     | 0.023 |    0.076 | 0.153 | 0.269 |                 16 |                 0.142 |
| naip_clay         |          21 |  0.257 | 0     | 0.095 |    0.247 | 0.394 | 0.494 |                 16 |                 0.332 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                                                                                                                          | lowest                                                                                                                                                                                                          |
|:------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| alphaearth_center | Temperate and Boreal Pacific Coastal Salt Marsh 0.60 (20); Western North America Warm Temperate Flooded and Swamp Forest 0.58 (262); Western North America Cool Temperate Forest 0.56 (320)      | North American Introduced Evergreen Broadleaf and Conifer Forest 0.09 (22); Western North American Interior Alkali-Saline Wetland 0.14 (33); Vancouverian and Rocky Mountain Grassland and Shrubland 0.22 (200) |
| forpt             | Western North America Cool Temperate Forest 0.58 (304); California Scrub 0.49 (492); North American Intermountain Basins Scrub Woodland 0.44 (106)                                               | Vancouverian and Rocky Mountain Grassland and Shrubland 0.08 (184); North American Introduced Evergreen Broadleaf and Conifer Forest 0.08 (21); Western North American Freshwater Marsh 0.13 (120)              |
| lidr_std          | California Scrub 0.31 (492); Western North America Cool Temperate Forest 0.28 (304); Madrean Forest and Woodland 0.22 (793)                                                                      | Western North American Cool Semi-Desert Scrub and Grassland 0.00 (267); Vancouverian and Rocky Mountain Grassland and Shrubland 0.00 (184); Western North American Interior Alkali-Saline Wetland 0.02 (31)     |
| lidr_std_terrain  | Western North America Cool Temperate Forest 0.41 (304); Western North American Cool Semi-Desert Scrub and Grassland 0.40 (267); California Scrub 0.36 (492)                                      | Vancouverian and Rocky Mountain Grassland and Shrubland 0.00 (184); Western North American Interior Alkali-Saline Wetland 0.03 (31); California Grassland and Meadow 0.05 (124)                                 |
| location_rff      | Western North American Cool Semi-Desert Scrub and Grassland 0.41 (275); Temperate and Boreal Pacific Coastal Salt Marsh 0.40 (20); North American Intermountain Basins Scrub Woodland 0.27 (108) | Western North American Interior Alkali-Saline Wetland 0.00 (33); Western North America Cool Temperate Forest 0.02 (320); Western North American Freshwater Marsh 0.03 (132)                                     |
| naip_clay         | Western North American Cool Semi-Desert Scrub and Grassland 0.54 (275); Western North America Cool Temperate Forest 0.50 (320); North American Intermountain Basins Scrub Woodland 0.49 (108)    | Western North American Interior Alkali-Saline Wetland 0.10 (33); North American Introduced Evergreen Broadleaf and Conifer Forest 0.10 (22); Western North American Freshwater Marsh 0.18 (132)                 |

## vegbench_macrogroup

Per-target metric: **f1**; 38 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |          38 |  0.257 | 0.059 | 0.09  |    0.206 | 0.388 | 0.529 |                 32 |                 0.292 |
| forpt             |          38 |  0.152 | 0     | 0.028 |    0.102 | 0.264 | 0.385 |                 32 |                 0.178 |
| lidr_std          |          38 |  0.07  | 0     | 0     |    0.012 | 0.109 | 0.17  |                 32 |                 0.083 |
| lidr_std_terrain  |          38 |  0.131 | 0     | 0.031 |    0.071 | 0.212 | 0.309 |                 32 |                 0.152 |
| location_rff      |          38 |  0.09  | 0     | 0.021 |    0.064 | 0.132 | 0.2   |                 32 |                 0.095 |
| naip_clay         |          38 |  0.199 | 0     | 0.075 |    0.175 | 0.32  | 0.414 |                 32 |                 0.233 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                                                                                      | lowest                                                                                                                                                               |
|:------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| alphaearth_center | Vancouverian Rainforest 0.64 (53); North American Pacific Coastal Salt Marsh 0.58 (20); Vancouverian Subalpine Forest 0.57 (76)                              | Cool Semi-Desert Alkali-Saline Wetlands 0.04 (11); Warm Interior Chaparral 0.07 (25); Warm Semi-Desert/Mediterranean Alkali-Saline Wetland 0.07 (22)                 |
| forpt             | Vancouverian Rainforest 0.53 (51); Intermountain Basins Pinyon-Juniper Woodland 0.42 (106); Californian-Vancouverian Montane and Foothill Forest 0.39 (170)  | Western Cordilleran montane-boreal wet meadow 0.00 (12); Western North America Vernal Pool 0.00 (11); Vancouverian Lowland Grassland and Shrubland 0.00 (42)         |
| lidr_std          | Vancouverian Rainforest 0.66 (51); California Chaparral 0.29 (266); Western North American Cool/Montane Sclerophyllous Evergreen Scrub 0.23 (83)             | California Annual and Perennial Grassland 0.00 (124); Cool Semi-desert wash and disturbance scrub 0.00 (31); North American Pacific Coastal Salt Marsh 0.00 (19)     |
| lidr_std_terrain  | Vancouverian Rainforest 0.65 (51); Western North American Cool/Montane Sclerophyllous Evergreen Scrub 0.38 (83); Vancouverian Subalpine Forest 0.38 (69)     | Western North America Vernal Pool 0.00 (11); Western North American Temperate Grassland and Meadow 0.00 (56); Vancouverian Lowland Grassland and Shrubland 0.00 (42) |
| location_rff      | North American Pacific Coastal Salt Marsh 0.40 (20); Vancouverian Subalpine Forest 0.32 (76); Vancouverian Coastal Dune and Bluff 0.21 (82)                  | California Chaparral 0.00 (290); California Coastal Scrub 0.00 (246); California Forest and Woodland 0.00 (820)                                                      |
| naip_clay         | Cool Semi-Desert Alkali-Saline Flats 0.52 (13); North American Pacific Coastal Salt Marsh 0.46 (20); Intermountain Basins Pinyon-Juniper Woodland 0.46 (108) | Cool Semi-Desert Alkali-Saline Wetlands 0.00 (11); Western Cordilleran montane-boreal wet meadow 0.04 (13); Western North America Vernal Pool 0.05 (11)              |

## vegbench_group

Per-target metric: **f1**; 73 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |          73 |  0.2   | 0.005 | 0.076 |    0.154 | 0.316 | 0.441 |                 53 |                 0.239 |
| forpt             |          72 |  0.122 | 0     | 0     |    0.076 | 0.172 | 0.319 |                 53 |                 0.154 |
| lidr_std          |          72 |  0.04  | 0     | 0     |    0     | 0.043 | 0.113 |                 53 |                 0.049 |
| lidr_std_terrain  |          72 |  0.085 | 0     | 0     |    0.04  | 0.127 | 0.247 |                 53 |                 0.103 |
| location_rff      |          73 |  0.052 | 0     | 0     |    0.021 | 0.057 | 0.181 |                 53 |                 0.053 |
| naip_clay         |          73 |  0.15  | 0     | 0     |    0.111 | 0.222 | 0.407 |                 53 |                 0.179 |

Highest and lowest f1 per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                                                                                                               | lowest                                                                                                                                                                                                |
|:------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| alphaearth_center | Vancouverian hypermaritime lowland rainforest 0.65 (53); Vancouverian evergreen broadleaf and mixed forest 0.56 (43); Western Great Basin montane conifer woodland 0.55 (108)         | Upland Vancouverian mixed woodland and forest 0.00 (25); Southwestern North American alkali marsh/seep vegetation 0.00 (15); Southern Vancouverian montane deciduous scrub 0.03 (19)                  |
| forpt             | Vancouverian hypermaritime lowland rainforest 0.65 (51); Californian montane conifer forest 0.51 (104); Vancouverian evergreen broadleaf and mixed forest 0.49 (41)                   | California annual herb/grass 0.00 (31); Californian mixed annual/perennial freshwater vernal pool / swale bottomland 0.00 (11); Californian montane chaparral 0.00 (35)                               |
| lidr_std          | Vancouverian hypermaritime lowland rainforest 0.52 (51); Vancouverian evergreen broadleaf and mixed forest 0.32 (41); Californian evergreen coniferous forest and woodland 0.23 (274) | Arid West freshwater emergent marsh 0.00 (39); California annual herb/grass 0.00 (31); California perennial grassland 0.00 (32)                                                                       |
| lidr_std_terrain  | Vancouverian hypermaritime lowland rainforest 0.57 (51); Western Cordilleran montane sclerophyll scrub 0.36 (48); Vancouverian evergreen broadleaf and mixed forest 0.34 (41)         | Californian warm temperate marsh/seep 0.00 (23); Californian mixed annual/perennial freshwater vernal pool / swale bottomland 0.00 (11); Rocky Mountain mesic subalpine forest and woodland 0.00 (14) |
| location_rff      | Great Basin cool semi-desert alkali basin group 0.38 (11); Mojavean semi-desert wash scrub 0.26 (26); Californian evergreen coniferous forest and woodland 0.24 (286)                 | Arid West freshwater emergent marsh 0.00 (39); California perennial grassland 0.00 (33); Californian maritime chaparral 0.00 (48)                                                                     |
| naip_clay         | Temperate Pacific tidal salt and brackish meadow 0.55 (20); Shadscale-saltbush cool semi-desert scrub 0.51 (13); Western Great Basin montane conifer woodland 0.48 (108)              | Southern Vancouverian montane deciduous scrub 0.00 (19); Northern Great Basin semi-desert grassland group 0.00 (13); Great Basin cool semi-desert alkali basin group 0.00 (11)                        |

## bbs_occurrence

Per-target metric: **auroc**; 358 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |         358 |  0.899 | 0.757 | 0.846 |    0.938 | 0.975 | 0.992 |                229 |                 0.889 |
| forpt             |         358 |  0.704 | 0.494 | 0.615 |    0.724 | 0.826 | 0.899 |                229 |                 0.714 |
| lidr_std          |         358 |  0.719 | 0.52  | 0.635 |    0.725 | 0.834 | 0.91  |                229 |                 0.723 |
| lidr_std_terrain  |         358 |  0.767 | 0.603 | 0.687 |    0.784 | 0.879 | 0.943 |                229 |                 0.772 |
| location_rff      |         358 |  0.858 | 0.685 | 0.789 |    0.885 | 0.961 | 0.991 |                229 |                 0.84  |
| naip_clay         |         353 |  0.836 | 0.664 | 0.775 |    0.879 | 0.942 | 0.97  |                228 |                 0.844 |

Highest and lowest auroc per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                                    | lowest                                                                                                     |
|:------------------|:-----------------------------------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------------|
| alphaearth_center | Olive Sparrow 1.00 (12); Lucy's Warbler 0.99 (14); California Towhee 0.99 (61)                             | Turkey Vulture 0.42 (21); Wood Duck 0.61 (14); Black-crowned Night Heron 0.65 (18)                         |
| forpt             | Pacific Wren 0.97 (38); (Pacific-slope Flycatcher) Western Flycatcher 0.95 (45); Varied Thrush 0.95 (47)   | Black-necked Stilt 0.34 (10); Bald Eagle 0.38 (11); Osprey 0.40 (18)                                       |
| lidr_std          | Pacific Wren 0.98 (38); Lark Bunting 0.92 (71); (Myrtle Warbler) Yellow-rumped Warbler 0.92 (58)           | American Barn Owl 0.24 (10); Little Blue Heron 0.39 (10); Black-crowned Night Heron 0.39 (18)              |
| lidr_std_terrain  | (Gray-headed Junco) Dark-eyed Junco 0.98 (28); Green-tailed Towhee 0.97 (86); Mountain Chickadee 0.96 (39) | American Barn Owl 0.41 (10); Turkey Vulture 0.44 (21); Black-crowned Night Heron 0.48 (18)                 |
| location_rff      | Olive Sparrow 1.00 (12); Pyrrhuloxia 0.99 (27); California Towhee 0.99 (61)                                | Rock Pigeon 0.34 (12); Red-tailed Hawk 0.47 (36); White-breasted Nuthatch 0.50 (17)                        |
| naip_clay         | Blue-winged Teal 0.99 (18); Lucy's Warbler 0.99 (14); White-throated Sparrow 0.98 (119)                    | Turkey Vulture 0.49 (21); American Barn Owl 0.52 (10); (Yellow-shafted Flicker) Northern Flicker 0.58 (17) |

## butterflies_occurrence

Per-target metric: **auroc**; 215 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |         215 |  0.734 | 0.492 | 0.589 |    0.733 | 0.957 | 0.992 |                 87 |                 0.661 |
| forpt             |         214 |  0.529 | 0.25  | 0.443 |    0.534 | 0.643 | 0.725 |                 87 |                 0.555 |
| lidr_std          |         214 |  0.531 | 0.372 | 0.456 |    0.53  | 0.605 | 0.687 |                 87 |                 0.555 |
| lidr_std_terrain  |         214 |  0.585 | 0.377 | 0.494 |    0.588 | 0.658 | 0.815 |                 87 |                 0.593 |
| location_rff      |         215 |  0.779 | 0.552 | 0.631 |    0.775 | 0.976 | 0.997 |                 87 |                 0.683 |
| naip_clay         |         215 |  0.725 | 0.498 | 0.612 |    0.703 | 0.867 | 0.98  |                 87 |                 0.673 |

Highest and lowest auroc per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                           | lowest                                                                                      |
|:------------------|:--------------------------------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------|
| alphaearth_center | Eurytides marcellus 0.94 (11); Colias eurytheme/philodice 0.94 (10); Battus philenor 0.93 (16)    | Satyrium liparops 0.37 (10); Erynnis sp. 0.42 (20); Satyrium titus 0.46 (13)                |
| forpt             | Celastrina ladon 0.78 (30); Poanes zabulon 0.78 (25); Boloria sp. 0.74 (15)                       | Satyrium liparops 0.31 (10); Satyrium titus 0.35 (13); Pontia protodice 0.38 (12)           |
| lidr_std          | Celastrina ladon 0.76 (30); Poanes zabulon 0.75 (25); Papilio glaucus | Papilio glaucus 0.71 (10) | Satyrium liparops 0.38 (10); Colias eurytheme/philodice 0.40 (10); Satyrium titus 0.40 (13) |
| lidr_std_terrain  | Celastrina ladon 0.81 (30); Poanes zabulon 0.79 (25); Eurema lisa 0.78 (13)                       | Phyciodes sp. 0.31 (11); Satyrium liparops 0.39 (10); Satyrium titus 0.40 (13)              |
| location_rff      | None Seen This Day 0.98 (11); Colias eurytheme/philodice 0.97 (10); Celastrina ladon 0.97 (30)    | Erynnis sp. 0.43 (20); Satyrodes appalachia 0.46 (26); Danaus plexippus 0.47 (102)          |
| naip_clay         | Celastrina ladon 0.96 (30); Boloria sp. 0.87 (15); Pontia protodice 0.86 (12)                     | Pierinae sp. 0.48 (29); Euphyes vestris 0.49 (35); Coenonympha tullia 0.50 (14)             |

## snapshot_usa_occurrence

Per-target metric: **auroc**; 150 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |         150 |  0.771 | 0.492 | 0.655 |    0.815 | 0.945 | 0.984 |                 69 |                 0.808 |
| forpt             |         148 |  0.655 | 0.384 | 0.556 |    0.649 | 0.798 | 0.935 |                 69 |                 0.679 |
| lidr_std          |         148 |  0.696 | 0.424 | 0.572 |    0.71  | 0.868 | 0.941 |                 69 |                 0.697 |
| lidr_std_terrain  |         148 |  0.725 | 0.481 | 0.605 |    0.722 | 0.899 | 0.96  |                 69 |                 0.731 |
| location_rff      |         150 |  0.746 | 0.482 | 0.603 |    0.778 | 0.936 | 0.979 |                 69 |                 0.768 |
| naip_clay         |         150 |  0.694 | 0.46  | 0.573 |    0.694 | 0.873 | 0.952 |                 69 |                 0.726 |

Highest and lowest auroc per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                         | lowest                                                                                  |
|:------------------|:------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------|
| alphaearth_center | Sciurus_griseus 0.99 (17); Callipepla_gambelii 0.99 (35); Vulpes_macrotis 0.99 (31)             | Neotoma_lepida 0.44 (13); Buteo_jamaicensis 0.47 (12); Baeolophus_bicolor 0.49 (13)     |
| forpt             | Sciurus_griseus 0.98 (17); Ammospermophilus_harrisii 0.97 (12); Corvus_corax 0.94 (38)          | Buteo_jamaicensis 0.38 (12); Quiscalus_quiscula 0.39 (31); Cathartes_aura 0.40 (16)     |
| lidr_std          | Pecari_tajacu 0.97 (44); Geococcyx_californianus 0.97 (63); Ammospermophilus_harrisii 0.97 (12) | Buteo_jamaicensis 0.41 (12); Strix_varia 0.44 (13); Canis_lupus 0.46 (18)               |
| lidr_std_terrain  | Lepus_townsendii 0.97 (25); Ammospermophilus_harrisii 0.97 (12); Pecari_tajacu 0.96 (44)        | Buteo_jamaicensis 0.37 (12); Strix_varia 0.42 (13); Peromyscus_leucopus 0.50 (15)       |
| location_rff      | Ammospermophilus_leucurus 1.00 (32); Canis_lupus 0.99 (18); Dipodomys_merriami 0.99 (25)        | Buteo_jamaicensis 0.35 (12); Castor_canadensis 0.42 (13); Hylatomus_pileatus 0.46 (13)  |
| naip_clay         | Pecari_tajacu 0.97 (47); Antilocapra_americana 0.96 (33); Falco_sparverius 0.95 (12)            | Corvus_brachyrhynchos 0.41 (27); Lontra_canadensis 0.42 (21); Vulpes_macrotis 0.48 (31) |

## satbird_winter_occupancy

Per-target metric: **auroc**; 587 targets.

| model             |   n_targets |   mean |   q10 |   q25 |   median |   q75 |   q90 |   n (n_test >= 10) |   mean (n_test >= 10) |
|:------------------|------------:|-------:|------:|------:|---------:|------:|------:|-------------------:|----------------------:|
| alphaearth_center |         587 |  0.925 | 0.828 | 0.892 |    0.955 | 0.982 | 0.993 |                505 |                 0.929 |
| forpt             |         584 |  0.791 | 0.664 | 0.731 |    0.815 | 0.865 | 0.908 |                501 |                 0.802 |
| lidr_std          |         584 |  0.724 | 0.603 | 0.664 |    0.721 | 0.794 | 0.865 |                501 |                 0.727 |
| lidr_std_terrain  |         584 |  0.808 | 0.671 | 0.737 |    0.822 | 0.89  | 0.941 |                501 |                 0.813 |
| location_rff      |         587 |  0.893 | 0.733 | 0.845 |    0.932 | 0.976 | 0.992 |                505 |                 0.899 |
| naip_clay         |         587 |  0.912 | 0.82  | 0.87  |    0.935 | 0.971 | 0.988 |                505 |                 0.915 |

Highest and lowest auroc per model (targets with >= 10 positive test rows; value, n_test in brackets):

| model             | highest                                                                                             | lowest                                                                                        |
|:------------------|:----------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------|
| alphaearth_center | Poecile_sclateri 1.00 (17); Brachyramphus_marmoratus 1.00 (13); Synthliboramphus_antiquus 1.00 (15) | Accipiter_striatus 0.63 (2142); Accipiter_cooperii 0.66 (3027); Bubo_virginianus 0.68 (1668)  |
| forpt             | Patagioenas_leucocephala 0.99 (11); Piranga_flava 0.97 (26); Brachyramphus_marmoratus 0.97 (12)     | Tympanuchus_phasianellus 0.48 (52); Spiza_americana 0.50 (15); Accipiter_striatus 0.56 (2034) |
| lidr_std          | Patagioenas_leucocephala 0.99 (11); Trogon_elegans 0.97 (15); Brachyramphus_marmoratus 0.95 (12)    | Buteo_lineatus 0.50 (2763); Leiothlypis_peregrina 0.51 (28); Cathartes_aura 0.52 (3091)       |
| lidr_std_terrain  | Patagioenas_leucocephala 0.99 (11); Poecile_sclateri 0.99 (15); Megascops_trichopsis 0.99 (10)      | Bubo_virginianus 0.54 (1587); Hylocichla_mustelina 0.54 (13); Accipiter_striatus 0.55 (2034)  |
| location_rff      | Pitangus_sulphuratus 1.00 (92); Icterus_pectoralis 1.00 (12); Patagioenas_leucocephala 1.00 (12)    | Columba_livia 0.56 (2562); Accipiter_striatus 0.59 (2142); Bubo_virginianus 0.59 (1668)       |
| naip_clay         | Dryobates_arizonae 1.00 (38); Icterus_pectoralis 1.00 (12); Junco_phaeonotus 1.00 (38)              | Accipiter_striatus 0.64 (2142); Accipiter_cooperii 0.66 (3027); Spiza_americana 0.67 (15)     |

## blm_aim

Per-target metric: **r2**; 8 targets.

| target                |   n_test | group     |   alphaearth_center |   forpt |   lidr_std |   lidr_std_terrain |   location_rff |   naip_clay |
|:----------------------|---------:|:----------|--------------------:|--------:|-----------:|-------------------:|---------------:|------------:|
| AH_SagebrushCover_pct |     4949 | cover_gap |               0.533 |   0.152 |      0.053 |              0.246 |          0.245 |       0.528 |
| AH_ShrubCover_pct     |     4949 | cover_gap |               0.546 |   0.169 |      0.046 |              0.192 |          0.161 |       0.501 |
| GapCover_101_plus_pct |     4493 | cover_gap |               0.588 |   0.063 |      0.029 |              0.18  |          0.369 |       0.457 |
| TotalFoliarCover_pct  |     4949 | cover_gap |               0.664 |   0.086 |      0.038 |              0.125 |          0.378 |       0.506 |
| Hgt_Herbaceous_Avg_cm |     4851 | height    |               0.411 |   0.019 |      0.017 |              0.068 |          0.224 |       0.245 |
| Hgt_Shrub_Avg_cm      |     4335 | height    |               0.347 |   0.182 |      0.129 |              0.175 |          0.169 |       0.264 |
| Hgt_Woody_Avg_cm      |     4557 | height    |               0.463 |   0.547 |      0.553 |              0.558 |          0.122 |       0.401 |
| NumSpp_Total_n        |     4949 | richness  |               0.296 |   0.17  |      0.047 |              0.139 |          0.145 |       0.22  |

## ofo_trees

Per-target metric: **r2**; 8 targets.

| target                    |   n_test | group        |   alphaearth_center |   forpt |   lidr_std |   lidr_std_terrain |   location_rff |   naip_clay |
|:--------------------------|---------:|:-------------|--------------------:|--------:|-----------:|-------------------:|---------------:|------------:|
| conifer_ba_m2ha           |       22 | basal_area   |               0.425 |   0.102 |      0.568 |              0.81  |          0.064 |      -0.027 |
| hardwood_ba_m2ha          |       22 | basal_area   |               0.636 |   0.698 |      0.759 |              0.728 |          0.117 |      -0.001 |
| live_ba_m2ha              |       22 | basal_area   |               0.276 |  -0.24  |      0.515 |              0.772 |         -0.537 |      -0.268 |
| snag_ba_m2ha              |       22 | basal_area   |               0.042 |  -0.447 |      0.005 |              0.253 |         -0.263 |      -0.992 |
| top_height_m              |       22 | height       |               0.266 |   0.349 |      0.736 |              0.77  |         -1.848 |      -0.45  |
| large_tree_density_per_ha |       22 | size_density |              -0.016 |   0.688 |      0.459 |              0.489 |         -0.028 |       0.06  |
| live_tree_density_per_ha  |       22 | size_density |               0.061 |   0.309 |      0.394 |              0.415 |         -0.386 |      -0.336 |
| qmd_cm                    |       22 | size_density |               0.01  |   0.672 |      0.69  |              0.64  |         -0.112 |       0.272 |
