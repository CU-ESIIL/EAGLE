"""Stage 1: download the BLM AIM LMF public file geodatabase and record its provenance.

Source: U.S. Department of the Interior, Bureau of Land Management (BLM), Geospatial Business Platform hub,
"BLM Natl AIM LMF Public Geodatabase", https://gbp-blm-egis.hub.arcgis.com/datasets/0ce997dbca754c608ecb52b39ccedea0/about
(ArcGIS Online item 0ce997dbca754c608ecb52b39ccedea0, public, file `BLM_Natl_AIM_LMF_Public.gdb.zip`, ~278 MB zipped,
~1.7 GB unzipped). The item is updated in place (no version numbers), so the item's `modified` time, the download time
and the zip's sha256 identify the copy that was used.

Usage (from the repo root):
  pixi run --manifest-path envs/eagle-bench python data_cleaning/blm_aim/01_download.py           # download now
  pixi run --manifest-path envs/eagle-bench python data_cleaning/blm_aim/01_download.py --zip F   # use a zip already downloaded

Outputs: datasets/raw/blm_aim/ (gitignored; on Delta a symlink to $WORK/datasets_raw/blm_aim):
  BLM_Natl_AIM_LMF_Public.gdb.zip, BLM_Natl_AIM_LMF_Public.gdb/ (unzipped), item_metadata.json (the ArcGIS item record),
  SOURCE.md; and data_cleaning/blm_aim/catalog/download_log.csv (url, item modified time, download time, bytes, sha256).
"""
import argparse
import hashlib
import json
import shutil
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "datasets/raw/blm_aim"
CAT = Path(__file__).parent / "catalog"
ITEM = "0ce997dbca754c608ecb52b39ccedea0"
HUB_URL = f"https://gbp-blm-egis.hub.arcgis.com/datasets/{ITEM}/about"
META_URL = f"https://www.arcgis.com/sharing/rest/content/items/{ITEM}?f=json"
DATA_URL = f"https://www.arcgis.com/sharing/rest/content/items/{ITEM}/data"
ZIP_NAME = "BLM_Natl_AIM_LMF_Public.gdb.zip"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def utc(ms=None):
    t = datetime.now(timezone.utc) if ms is None else datetime.fromtimestamp(ms / 1000, timezone.utc)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", type=Path, help="an already downloaded BLM_Natl_AIM_LMF_Public.gdb.zip")
    a = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    CAT.mkdir(exist_ok=True)
    with urllib.request.urlopen(META_URL, timeout=60) as r:
        meta = json.load(r)
    (RAW / "item_metadata.json").write_text(json.dumps(meta, indent=1))
    out = RAW / ZIP_NAME
    if a.zip:
        if a.zip.resolve() != out.resolve():
            shutil.copyfile(a.zip, out)
        fetched = "copied from " + str(a.zip)
    else:
        print(f"downloading {DATA_URL} ({meta.get('size', 0) / 1e6:.0f} MB)")
        with urllib.request.urlopen(DATA_URL, timeout=600) as r, open(out, "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
        fetched = utc()
    with zipfile.ZipFile(out) as z:
        z.extractall(RAW)
    gdb = sorted(RAW.glob("*.gdb"))
    assert gdb, "no .gdb folder in the zip"
    row = dict(file=ZIP_NAME, url=DATA_URL, hub_page=HUB_URL, item_title=meta.get("title"),
               item_modified_utc=utc(meta["modified"]), downloaded_utc=fetched, bytes=out.stat().st_size, sha256=sha256(out),
               unzipped=gdb[0].name)
    pd.DataFrame([row]).to_csv(CAT / "download_log.csv", index=False)
    (RAW / "SOURCE.md").write_text(
        "# BLM AIM LMF public geodatabase (gitignored)\n\n"
        f"\"{meta.get('title')}\" from the U.S. Department of the Interior, Bureau of Land Management Geospatial Business "
        f"Platform hub: {HUB_URL} (ArcGIS item {ITEM}, item last modified {row['item_modified_utc']}). Downloaded by "
        f"`data_cleaning/blm_aim/01_download.py` from {DATA_URL}; download time, size and sha256 in "
        "`data_cleaning/blm_aim/catalog/download_log.csv`; the full item record (description, license, credits) in "
        "`item_metadata.json`.\n\nCredits (item record): " + str(meta.get("accessInformation")) + "\n")
    print(pd.Series(row).to_string())


if __name__ == "__main__":
    main()
