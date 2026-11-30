"""Where the derived features of every model live, so a probe needs only a model name and one directory.

All derived features sit under one features directory (copy that directory to run the probes on another machine):

    <features>/
      alphaearth/part_<task>_<n>.parquet       AlphaEarth points (01_extract_aef_ee.py): key, c00..c63 (+ d00..d63)
      naip_clay/<task>.parquet                 Clay v1.5 NAIP, disc-pooled per point (09_fetch_naip_clay.py)
      forpt/r<R>_z/part_*.parquet              ForPT cookie embeddings per lidar radius (04_embed_forpt.py)
      lidr_stdmetrics/r<R>/part_*.parquet      lidR stdmetrics + terrain per lidar radius (05_lidr_metrics.py)
      satclip/satclip-vit16-l{10,40}.ckpt      SatCLIP location-encoder weights (08_satclip_probe.py embeds on the fly)

The features directory is, in order: the --features-dir argument, $EAGLE_FEATURES, or datasets/raw/features in the
repo (gitignored; on Delta a symlink to $WORK/benchmarking/features). Location (06_location_baseline.py) needs nothing.
Working files of the producers (NAIP partial sums and file index, AEF COG index, model weights, cookies) stay outside.
"""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DIR = REPO_ROOT / "datasets/raw/features"

LIDR_EXCLUDE = r"^i|^n$|^area$"  # intensity metrics and point count: sensor/flight, not vegetation (2026-11-29)

# model name -> how 02_linear_probe.py reads it. kind: "aef" (point table, `pooling` = centre pixel or disc),
# "naip_clay" (one pooled table per task), "cookie" (shards keyed by als_site_id; "{radius}" = the task's lidar radius)
FEATURE_SETS = {
    "alphaearth_center": dict(kind="aef", path="alphaearth", pooling="center"),
    "naip_clay": dict(kind="naip_clay", path="naip_clay"),
    "forpt": dict(kind="cookie", path="forpt/r{radius}_z"),
    "lidr_std_terrain": dict(kind="cookie", path="lidr_stdmetrics/r{radius}", exclude=LIDR_EXCLUDE),
    "lidr_std": dict(kind="cookie", path="lidr_stdmetrics/r{radius}", exclude=LIDR_EXCLUDE + r"|^terrain_|^n_ground$"),
}

SATCLIP_CKPT = {"satclip_l10": "satclip/satclip-vit16-l10.ckpt", "satclip_l40": "satclip/satclip-vit16-l40.ckpt"}


def features_dir(arg=None):
    """The features directory: `arg` if given, else $EAGLE_FEATURES, else datasets/raw/features."""
    return Path(arg or os.environ.get("EAGLE_FEATURES") or DEFAULT_DIR).expanduser()


def resolve(name, root=None):
    """Spec dict of feature set `name` with `path` made absolute under the features directory."""
    if name not in FEATURE_SETS:
        raise SystemExit(f"unknown feature set {name!r}; known: {', '.join(FEATURE_SETS)}")
    spec = dict(FEATURE_SETS[name])
    spec["path"] = str(features_dir(root) / spec["path"])
    return spec
