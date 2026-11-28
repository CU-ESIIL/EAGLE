# BLM AIM LMF evaluation set

This table has one row per field plot visit of the BLM AIM Landscape Monitoring Framework (LMF):
- 9,911 visits, 2011–2025, on western US rangelands (NV, WY, ID, OR, UT, CA, CO, MT, AZ, NM; a few in SD, WA, ND).
- Each visit has BLM's terrestrial core indicators: cover, canopy gaps, heights, richness and soil stability.
- Each visit is matched to the 3DEP lidar product collected within 3 years of the visit (244 products).

It was built by `data_cleaning/blm_aim/` from the public "BLM Natl AIM LMF Public Geodatabase" (BLM Geospatial Business Platform, item `0ce997dbca754c608ecb52b39ccedea0`, copy of 2026-10-09). **Acronyms, measurement protocols and every cleaning decision are explained in `data_cleaning/blm_aim/README.md`.**

## Files

| file | content |
|---|---|
| `blm_aim_eval.parquet` | the table (columns below) |
| `targets.csv` | regression targets of the `blm_aim` task: column, unit, reporting group, description, why, counts. Generated from `data_cleaning/blm_aim/targets.yaml` (edit there). |
| `blm_aim_split_counts.csv` | every indicator: non-null and non-zero rows in train and test |
| `figures/` | `01_map_split.png`, `02_years_and_year_gap.png`, `03_target_distributions.png` |

## Columns

- **Ids**
  - `PrimaryKey`: plot visit; unique; the registry id.
  - `PlotKey`: equal to `PrimaryKey`.
  - `DesignPointKey`: plot location; 302 locations are visited twice.
  - `SegmentPolygonID`: the primary sampling unit (PSU); the split unit.
- **Location and time**
  - `lat`, `lon`: WGS84, converted from the NAD83 plot centre.
  - `year`, `month`: from `DateVisited`.
- **Targets** (in `targets.csv` order):
  - `TotalFoliarCover_pct`, `AH_ShrubCover_pct`, `AH_SagebrushCover_pct`, `GapCover_101_plus_pct`
  - `Hgt_Woody_Avg_cm`, `Hgt_Shrub_Avg_cm`, `Hgt_Herbaceous_Avg_cm`
  - `NumSpp_Total_n`
- **Other indicators** (83 more): AIM names with units appended.
  - `AH_*_pct` any-hit cover, `FH_*_pct` first-hit cover, `BareSoilCover_pct`
  - `GapCover_<class>_pct`; `Hgt_*_cm`
  - `NumSpp_*_n`; `SoilStability_*_class` (1–6); `SagebrushShape_*_n`
  - NaN = not measured, or the plant group is absent (heights).
- **Plot metadata**
  - `DesignName`, `Stratum`
  - `AdminState`, `State`, `CountyName`, `FIPS`, `MLRA`
  - `EcologicalSiteId`, `EcolSiteName`, `ownership`, `slope_pct`
  - `location_type` (`Field` GPS fix or `Target` design location), `plot_radius_m` (22.86), `plot_area_m2`
  - `SagebrushShape_All_Predominant`
  - `canopy_gap_records` (False = no gap data; GapCover is NaN)
  - `DateVisited`, `Latitude_NAD83`, `Longitude_NAD83`
- **Split**: `test_split` (True = test).
- **Lidar**: `product_name_AWS`, `collection_year_AWS`, `year_diff_AWS` (0–3), `signed_year_diff` (collection minus survey year), `als_site_id`.

## Recommended use

- **Analysis radius:** 22.9 m, the plot radius (registry `radius`). The indicators describe the 45.7 m transects inside this circle.
- **Split:** whole PSUs, 4,962 train / 4,949 test. PSUs are small (plots in a PSU are a few hundred metres apart), so neighbouring train and test plots can be closer than in the 0.25° block-split datasets.
- **Scoring:** report R² **per target** and the **mean R² within each group** (`cover_gap`, `height`, `richness`; `targets.csv`), not one mean over all targets. `eagle_bench` does this automatically: `r2__<group>` in the probe summary.

## Caveats

- **GapCover**:
  - It covers gaps in *any* plant canopy, annuals and trees included, with a minimum recorded gap of 1 ft. So `GapCover_25_50` effectively covers 30.5–50 cm.
  - 945 rows have no gap records and NaN GapCover. In the source they are 0, which is wrong for at least part of them.
- **Few trees**: tree cover is 0 on 87% of plots, and the rest is mostly open pinyon–juniper. This is not a forest dataset.
- **Heights**: these are the means of the tallest plant per station, not canopy height models. Woody heights have outliers up to about 16 m (trees).
- **Year gap ≤ 3:** herbaceous cover and height can change a lot within 3 years (annual grasses, drought, fire). `year_diff_AWS` allows a stricter subset.
- **Sampling weights:** LMF is a probability sample. Population-level estimates need the design weights (`F_POINTWEIGHT` in the source), which are not used or included here.
