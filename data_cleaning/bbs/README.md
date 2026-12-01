# BBS ingestion

Breeding Bird Survey stop-1 counts matched to 3DEP lidar. Output: [datasets/BBS_eval/](../../datasets/BBS_eval/README.md), one row per route.

| step | does | writes |
|---|---|---|
| `bbs_to_parquet.ipynb` (legacy, does not run as is) | raw BBS CSVs -> stop-1 wide table of common names, per route and year | `datasets/BBS/50-StopData*.parquet`, `Routes_withID.parquet` |
| `match_bbs_als_and_split.ipynb` (legacy; cell 10 uses an undefined `test_routes`) | 3DEP match per route (product nearest 2026, surveys within 3 years of it kept), split by route | `datasets/BBS/BBS_train_test.parquet` |
| `scripts/litePT/check_lidar_sources.py --dataset bbs` | adds `als_site_id`, `als_n_points` | `datasets/BBS/BBS_train_test_als_available.parquet` (route-year table) |
| `01_route_table.py` | pools years to one row per route; mean survey year (`year`) and lidar collection year kept separately; drops hybrid and form taxa | `datasets/BBS_eval/bbs_eval.parquet`, `species_summary.csv` |

Run `python data_cleaning/bbs/01_route_table.py` from the repo root (seconds). It replaces `route_presence.py` (a route-level table built before the lidar check and never used).
