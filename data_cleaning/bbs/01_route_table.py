"""BBS evaluation table: one row per route (= one lidar cookie), species occurrence pooled over survey years.

Input: datasets/BBS/BBS_train_test_als_available.parquet, one row per route and survey year (stop-1 counts; surveys
within +/-3 years of the route's 3DEP product; made by scripts/litePT/check_lidar_sources.py from BBS_train_test.parquet,
see data_cleaning/bbs/*.ipynb). Every route has one location, one 3DEP product and one split (asserted).

Output: datasets/BBS_eval/bbs_eval.parquet (+ species_summary.csv), one row per route:
  RouteID, lat, lon          route start point
  year                       survey year, the rounded MEAN of the route's survey years (reference year for imagery)
  year_mean, first_year, last_year, n_years   the survey years pooled into the labels
  product_name_AWS, collection_year_AWS       the route's 3DEP product and its collection year (kept separate from `year`)
  year_diff_AWS              |year - collection_year_AWS|;  year_diff_AWS_max = largest gap over the pooled surveys (<= 3)
  als_site_id, als_n_points  cookie id and point count
  test_split                 True = test (unit split by route, from the source table)
  occ__<species>             1 if the species was counted at stop 1 in any pooled survey year, else 0

Hybrids, subspecies forms ("(Oregon Junco) Dark-eyed Junco") and form-of-hybrid taxa are dropped (24 columns); species
absent from every route are dropped. Stricter species sets (>= N routes per split) are an evaluation setting.

    python data_cleaning/bbs/01_route_table.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "datasets/BBS/BBS_train_test_als_available.parquet"
OUT = REPO / "datasets/BBS_eval"
META = ["RouteID", "RouteDataID", "Year", "Latitude", "Longitude", "product_name_AWS", "collection_year_AWS",
        "test_split", "als_site_id", "als_n_points"]


def is_non_species(name):
    """Hybrid, subspecies form or hybrid-form taxon: 'hybrid A x B', '(Form) Species', "Brewster's Warbler (A x B)"."""
    return name.startswith(("hybrid ", "(")) or " x " in name


def main():
    OUT.mkdir(exist_ok=True)
    d = pd.read_parquet(SRC)
    species = [c for c in d.columns if c not in META]
    dropped = [c for c in species if is_non_species(c)]
    species = [c for c in species if c not in dropped]

    keys = ["Latitude", "Longitude", "product_name_AWS", "collection_year_AWS", "test_split", "als_site_id", "als_n_points"]
    g = d.groupby("RouteID")
    assert (g[keys].nunique() <= 1).all().all(), "a route has more than one location, product, cookie or split"
    r = g[keys].first().rename(columns={"Latitude": "lat", "Longitude": "lon"})
    r["year_mean"] = g.Year.mean()
    r["year"] = r.year_mean.round().astype(int)
    r["first_year"], r["last_year"], r["n_years"] = g.Year.min(), g.Year.max(), g.Year.nunique()
    r["collection_year_AWS"] = r.collection_year_AWS.astype(int)
    r["year_diff_AWS"] = (r.year - r.collection_year_AWS).abs()
    r["year_diff_AWS_max"] = (d.Year - d.collection_year_AWS).abs().groupby(d.RouteID).max()
    assert r.year_diff_AWS_max.max() <= 3

    occ = (g[species].max() > 0).astype(np.int8)
    occ = occ.loc[:, occ.sum() > 0]
    occ.columns = [f"occ__{c}" for c in occ.columns]
    cols = ["lat", "lon", "year", "year_mean", "first_year", "last_year", "n_years", "product_name_AWS",
            "collection_year_AWS", "year_diff_AWS", "year_diff_AWS_max", "als_site_id", "als_n_points", "test_split"]
    out = r[cols].join(occ).reset_index()
    out.to_parquet(OUT / "bbs_eval.parquet", index=False)

    te = out.test_split.to_numpy()
    s = pd.DataFrame({"species": [c[5:] for c in occ.columns], "n_train": occ[~te].sum().to_numpy(),
                      "n_test": occ[te].sum().to_numpy()})
    s["prevalence_train"] = (s.n_train / (~te).sum()).round(4)
    s["prevalence_test"] = (s.n_test / te.sum()).round(4)
    s.to_csv(OUT / "species_summary.csv", index=False)
    ok = ((s.n_train >= 20) & (s.n_test >= 20) & ((~te).sum() - s.n_train >= 20) & (te.sum() - s.n_test >= 20)).sum()
    print(f"{len(d)} route-years -> {len(out)} routes ({(~te).sum()} train / {te.sum()} test); "
          f"{len(dropped)} hybrid/form columns dropped; {occ.shape[1]} species present on >= 1 route, "
          f"{ok} with >= 20 presences and absences in both splits; years per route median {int(r.n_years.median())}")


if __name__ == "__main__":
    main()
