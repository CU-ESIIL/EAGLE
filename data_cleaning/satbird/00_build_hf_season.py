"""Stage 0 (once per season): repackage a SatBird season from the original Google Drive archive into the layout of
the HF dataset sammlapp/SatBird-labels, and optionally upload it there.

The original archive (e.g. USA_summer.tar.gz, ~100 GB with imagery) is streamed and only its non-image members are
extracted by `fetch_season.sh` (images/, images_visual/, environmental/ skipped). From that extract this script writes
<out>/<season>/:
  hotspots.parquet  every column of SatBird's train/valid/test_split.csv except `geometry`, plus `split`
                    (train/valid/test, from which CSV the row came), `num_complete_checklists_targets` and `probs`
                    (the encounter-rate vector of targets/<hotspot_id>.json, in the order of species_list.txt)
  the original files unmodified: *_split.csv, the other hotspot CSVs, species_list.txt, range_maps.pkl,
  stats/stats/*.npy (normalization statistics, as in USA_winter)
Same format as the USA_winter folder already on HF (checked against it: column names, dtypes, probs length).

Usage (any env with pandas + huggingface_hub, e.g. envs/satclip):
  python data_cleaning/satbird/00_build_hf_season.py --extract $WORK/datasets_raw/satbird/USA_summer \
      --season USA_summer --out $WORK/datasets_raw/satbird/hf_upload [--upload]
Then `01_download.py` fetches it like any other season.
"""
import argparse
import json
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

REPO = "sammlapp/SatBird-labels"
SPLITS = {"train": "train_split.csv", "valid": "valid_split.csv", "test": "test_split.csv"}
STATS = ["env_means.npy", "env_stds.npy", "means_images_visual.npy", "means_rgbnir.npy", "stds_images_visual.npy",
         "stds_rgbnir.npy"]


def main():
    """Build <out>/<season>/ from the extract; --upload pushes that folder to the HF dataset."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--extract", type=Path, required=True)
    ap.add_argument("--season", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--upload", action="store_true")
    a = ap.parse_args()
    out = a.out / a.season
    (out / "stats/stats").mkdir(parents=True, exist_ok=True)

    d = pd.concat([pd.read_csv(a.extract / f, index_col=None).assign(split=s) for s, f in SPLITS.items()],
                  ignore_index=True)
    d = d.drop(columns=[c for c in d.columns if c == "geometry" or c.startswith("Unnamed")])
    assert d.hotspot_id.is_unique, "a hotspot is in more than one split file"
    n_species = len((a.extract / "species_list.txt").read_text().split("\n")) - \
        (a.extract / "species_list.txt").read_text().endswith("\n")

    def target(h):
        """(probs, num_complete_checklists) of targets/<h>.json."""
        t = json.loads((a.extract / "targets" / f"{h}.json").read_text())
        return np.asarray(t["probs"], dtype=np.float64), int(t["num_complete_checklists"])

    with ThreadPoolExecutor(32) as ex:  # 122k small files on /work: latency-bound
        res = list(ex.map(target, d.hotspot_id))
    d["num_complete_checklists_targets"] = [r[1] for r in res]
    d["probs"] = [r[0] for r in res]
    assert all(len(p) == n_species for p in d.probs), "probs length != species list"
    d.to_parquet(out / "hotspots.parquet", index=False)
    print(d.split.value_counts().to_string(), f"\n{len(d)} hotspots, {n_species} species", flush=True)

    for f in [*SPLITS.values(), "species_list.txt", "range_maps.pkl", *[p.name for p in a.extract.glob("*hotspots*.csv")]]:
        shutil.copyfile(a.extract / f, out / f)
    for f in STATS:
        shutil.copyfile(a.extract / "stats" / f, out / "stats/stats" / f)

    if a.upload:
        from huggingface_hub import HfApi
        HfApi().upload_folder(repo_id=REPO, repo_type="dataset", folder_path=str(out), path_in_repo=a.season,
                              commit_message=f"Add {a.season} (labels, split, metadata; no imagery)")
        print(f"uploaded to https://huggingface.co/datasets/{REPO}/tree/main/{a.season}")


if __name__ == "__main__":
    main()
