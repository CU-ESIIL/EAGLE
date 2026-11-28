# BLM AIM LMF: rangeland plot indicators

Field plots of the U.S. Bureau of Land Management (**BLM**) **AIM** program (Assessment, Inventory, and Monitoring), **LMF** component (Landscape Monitoring Framework). Each row is one plot visit with BLM's terrestrial core indicators: vegetation cover by plant group, canopy gaps, plant heights, species richness and soil stability. The benchmark uses them as a regression task (`blm_aim`).

## Terms and acronyms

| term | meaning |
|---|---|
| **AIM** | BLM's Assessment, Inventory, and Monitoring program: standard field methods ("core indicators", BLM Technical Note 440) on public rangelands. |
| **LMF** | Landscape Monitoring Framework: the part of AIM sampled with a national, statistically designed network. It was run with the USDA NRCS and uses NRI field methods and sample frame. This dataset is LMF only, not the larger AIM "TerrADat" set. |
| **NRCS / NRI** | USDA Natural Resources Conservation Service, National Resources Inventory. LMF plots follow the NRI rangeland protocol. |
| **PSU** | Primary sampling unit. LMF is a two-stage design: first a random sample of areas (PSUs; NRI "segments", typically about 160 acres / 65 ha), then 1–3 random plots inside each. In this data a PSU is `SegmentPolygonID` (county FIPS + PSU code, e.g. `56003_100103B`). |
| **plot** | A circle of radius 75 ft = **22.86 m** (1,641.7 m²; `F_POINTCOORDINATES.plotradius`) around a monumented centre. Two 150 ft (45.7 m) transects cross at the centre (directions `nesw` and `nwse`). |
| `PrimaryKey` | One plot **visit** (survey year + state/county + PSU + point, e.g. `2023563100103B1`). This is the row id. |
| `DesignPointKey` | One plot **location** across visits. 302 locations appear twice in the eval table. |
| `DesignName` | The LMF sample draw: `LMF_2011`, `LMF_2014`, `LMF_2024`. |
| `Stratum` | The LMF design stratum (`Type I` / `Type II`), as recorded. It is not used here. |
| **LPI** | Line-point intercept: a pin is dropped every 3 ft along both transects (about 100 drops per plot). Everything it touches is recorded from top to bottom. |
| **AH_ / FH_** | Cover from LPI as % of pin drops. **Any-hit** (`AH_`): the class is touched anywhere in the canopy column, so groups overlap and can sum to more than 100. **First-hit** (`FH_`): only the top hit counts, so the classes partition the drops. |
| `TotalFoliarCover` | % of drops whose first hit is plant canopy (any species, live or dead). |
| `BareSoilCover` | % of drops that hit soil with nothing above it. |
| **canopy gap** | A stretch of transect with no plant canopy over it, recorded when it is at least 1 ft (30.5 cm) long. `GapCover_<a>_<b>` is the % of the 2 × 150 ft of transect lying in gaps of length a–b cm. Classes: 25–50 (in practice 30.5–50), 51–100, 101–200 and 200+. |
| `Hgt_*_Avg` | Mean height (cm) of the tallest plant of a group, measured at stations along the transects. NaN when the group is absent. |
| `NumSpp_*` | Number of species found in the plot's species inventory. |
| `SoilStability_*` | Soil aggregate stability class, 1 (unstable) to 6 (stable). |
| **3DEP** | USGS 3D Elevation Program airborne lidar. Here, the product collected nearest in time to the plot visit. |

**Canopy gaps are measured over all plant canopy, trees included.** NRI records two gap types:
- `canopy`: any plant, annuals included.
- `peren`: perennial plants only.

Recomputing the four GapCover classes from the raw intervals (`F_GINTERCEPT`) matches the indicator table exactly for `canopy` (r = 1.000) but not for `peren` (r = 0.73–0.85). See `catalog/gap_definition_check.csv`. No height cutoff is applied, so tree crowns close gaps too: about 13% of eval plots have tree cover, almost all pinyon–juniper.

## Raw data

Source: U.S. Department of the Interior, Bureau of Land Management, Geospatial Business Platform hub, **"BLM Natl AIM LMF Public Geodatabase"**: <https://gbp-blm-egis.hub.arcgis.com/datasets/0ce997dbca754c608ecb52b39ccedea0/about>
- ArcGIS item `0ce997dbca754c608ecb52b39ccedea0`, public.
- The item is updated in place without version numbers.
- The copy used here: item last modified 2026-10-09, downloaded 2026-11-28, zip sha256 in `catalog/download_log.csv`.
- Credits (item record): BLM AIM Program, USDA ARS Jornada Experimental Range, Iowa State University CSSM, USDA NRCS.

`01_download.py` writes the following to `datasets/raw/blm_aim/` (gitignored; on Delta a symlink to `$WORK/datasets_raw/blm_aim`):
- `BLM_Natl_AIM_LMF_Public.gdb.zip` (278 MB) and the unzipped `.gdb` (about 1.7 GB)
- `item_metadata.json` (description, license, credits)
- `SOURCE.md`

The geodatabase holds 24,024 plot visits, 2011–2025. Layers used:
- `I_Indicators`: one row per visit, the indicators, NAD83 point geometry.
- `F_POINTCOORDINATES`: plot layout, field vs target coordinates.
- `F_POINT`: slope, MLRA, ownership.
- `F_GINTERCEPT`: raw gap intervals, used only for the check above.

The species table (`I_Species`, about 400k rows of per-species cover and height) and the soil and rangeland-health tables are not used.

**Re-download check (2026-11-28).** The first export (2026-11-12) used an earlier copy of the same item with 21,749 visits, 2011–2024. The current copy adds the 2025 season (2,275 visits) and is otherwise identical:
- For the 9,233 rows of the first eval table, all 134 shared columns agree exactly. The only exception is `GlobalID`, an internal database key.
- The rebuilt table reproduces those rows' coordinates, 3DEP products, `als_site_id` and split exactly, and adds 678 plot visits from 2025.

## Run order

From the repo root, with `pixi run --manifest-path envs/eagle-bench python data_cleaning/blm_aim/<script>`. The whole run takes about 2 minutes plus the download.

| script | does |
|---|---|
| `01_download.py` | downloads the zip, records hashes and the item record |
| `02_extract_plots.py` | one row per visit: WGS84 coordinates, year, indicators with units in the names, gap-record fix, checks |
| `03_filter_split_match_als.py` | filters, split by PSU, 3DEP match, year-gap counts |
| `04_export.py` | eval table, `targets.csv` (from `targets.yaml`), split counts, figures |
| `targets.yaml` | **the choice of regression targets and their reporting groups** (see below) |
| `blm_aim_explore_and_match.ipynb` | first exploration, 2026-11; superseded, kept for reference |

## Coordinates

The `I_Indicators` geometry is NAD83, EPSG:4269, read from the layer. It is identical to its `Latitude_NAD83` / `Longitude_NAD83` columns.
- Converted with `eagle_als.crs.to_wgs84`.
- `catalog/crs_check.csv`: 0 problems.

These are the reported plot-centre coordinates (`location_type`):
- the field GPS fix (98%), or
- the design (target) location when no fix was recorded (`Target`, 106 eval rows).

In the full table the median target-to-field distance is 0.6 m. No plot is recorded as moved.

## Cleaning rules

Indicators (stage 2; no rows dropped):
- **Empty or constant columns dropped** (`catalog/dropped_constant_columns.csv`, 14 columns): `AH_SagebrushCover_Live`, the duff, vagrant lichen, cyanobacteria and embedded-litter covers, invasive shrub/sub-shrub/succulent/tree cover, and `Hgt_Sagebrush_Live_Avg`. They are 0 or NaN on every plot, so they carry no information.
- **GapCover set to NaN where there are no canopy-gap records.** 2,115 of 24,024 visits (945 in the eval table) have no `canopy` rows in `F_GINTERCEPT`, but `I_Indicators` gives them GapCover = 0. A zero there could mean "no gap ≥ 1 ft" or "not recorded", and some of these plots have 0% foliar cover, where "no gaps" is impossible. They are set to NaN; the flag `canopy_gap_records` keeps the information.
- **Derived: `GapCover_101_plus`** = `GapCover_101_200` + `GapCover_200_plus` (gaps longer than 1 m).
- **Units in the column names**: cover and gap `_pct`, heights `_cm`, counts `_n`, soil stability `_class`. The AIM names are kept in front, so they can be looked up in the AIM documentation.
- All 91 kept indicators, with coverage and share of zeros over all 24,024 visits: `catalog/indicator_summary.csv`.

Rows (stage 3; `catalog/filter_counts.csv`):

| step | plot visits | dropped |
|---|---|---|
| plot visits in `I_Indicators` | 24,024 | |
| valid coordinates inside the US | 24,024 | 0 |
| ≥ 4 decimals in lat or lon | 24,024 | 0 |
| plot not moved from its design location | 24,024 | 0 |
| covered by a 3DEP product with a collection year | 21,169 | 2,855 |
| \|collection year − survey year\| ≤ 3 | **9,911** | 11,258 |

Why each rule:
- Coordinates and decimals: a 22.9 m plot needs a location good to about 10 m.
  - The source stores 6 decimals. A row is dropped only if **both** coordinates have fewer than 4, because one coordinate ending in `000` happens by chance (57 rows).
- "Not moved" guards against plots relocated in the field. None are.
- Year gap: the protocol default N = 3. The rangeland vegetation changes year to year (annual grasses, fire), so a smaller N is a defensible alternative for the herbaceous targets.

Year-gap trade-off (`catalog/year_gap_counts.csv`):

| N | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| plot visits | 1,473 | 4,225 | 7,230 | 9,911 | 12,528 | 15,125 |

`derived/plots_als_covered.parquet` keeps every covered visit with its gap, so another N can be applied without re-matching.

## Split

`test_split` = `eagle_als.splits.unit_split(df, "SegmentPolygonID")`:
- Whole PSUs go to train or test by a hash of the PSU id and the repo seed.
- Plots sharing a PSU (a few hundred metres apart, same landscape) and revisits of a plot (same `DesignPointKey`, always in the same PSU) are never split.
- The hash depends only on the PSU id, so adding survey years (2025 here) does not move any existing row.
- This is the rule of the first export (2026-11-12) and is **frozen**.
- It replaces the repo-default 0.25° spatial blocks because the design already defines the sampling units. PSUs are smaller than the blocks, so test plots can be closer to train plots than in the block-split datasets. Neighbouring PSUs can share a landscape, so scores may be slightly optimistic compared with a block split.

Result: 4,962 train / 4,949 test plot visits (test share 0.499), 5,046 PSUs (1–4 rows each, median 2).

## Targets and reporting

**Where the targets are chosen: [`targets.yaml`](targets.yaml).**
- Each entry has a column, a reporting `group`, a description and a reason.
- `04_export.py` checks the columns and writes `datasets/BLM_AIM_eval/targets.csv`.
- The registry entry (`targets:`) points at that CSV, and `eagle_bench.tasks` loads whatever it lists. No target list is kept in code.

Current set (user, 2026-11-28):

| group | targets |
|---|---|
| `cover_gap` | `TotalFoliarCover_pct`, `AH_ShrubCover_pct`, `AH_SagebrushCover_pct`, `GapCover_101_plus_pct` |
| `height` | `Hgt_Woody_Avg_cm`, `Hgt_Shrub_Avg_cm`, `Hgt_Herbaceous_Avg_cm` |
| `richness` | `NumSpp_Total_n` |

The targets measure different things, so results are reported **per target** and as the **mean R² within each group** (`r2__cover_gap`, `r2__height`, `r2__richness`), not as one mean over all targets:
- `02_linear_probe.py` writes the group means to `summary.csv`, and a per-target table to `summary.md` and `per_target.csv`.
- `07_unified_summary.py` shows one row per group and one per target.

The first export (2026-11-12) used 12 targets; they are listed in `targets.yaml`.

## Outputs

`datasets/BLM_AIM_eval/`: `blm_aim_eval.parquet`, `targets.csv`, `blm_aim_split_counts.csv`, `figures/`. See the README there. Registry entry `blm_aim`:
- radius 22.9 m (the plot radius)
- id `PrimaryKey`
