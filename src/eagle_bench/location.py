"""Location-only features: latitude/longitude -> random Fourier features (RFF).

The point is placed on a sphere of Earth's radius (km) and projected on random directions at several length
scales: feature = cos(w . xyz + b) with w ~ N(0, I / scale^2) and b ~ U(0, 2 pi). A linear model on these can fit
smooth spatial patterns at any of the scales, so a probe on them measures how much of a task is predictable from
position alone. Used by 06_location_baseline.py (location as a feature set) and by 02_linear_probe.py
--with-location (location as the base that another feature set has to add to). Same defaults and seed in both,
so the location features are identical.
"""

import numpy as np

EARTH_KM = 6371.0
SCALES_KM = (10, 30, 100, 300, 1000, 3000)
N_PER_SCALE = 32  # 6 scales x 32 = 192 features


def rff(lat, lon, scales_km=SCALES_KM, n_per_scale=N_PER_SCALE, seed=0):
    """(n, len(scales_km) * n_per_scale) float32; rows with a missing lat/lon are NaN."""
    lat, lon = np.asarray(lat, float), np.asarray(lon, float)
    la, lo = np.radians(lat), np.radians(lon)
    xyz = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1) * EARTH_KM
    rng = np.random.default_rng(seed)
    feats = []
    for s in scales_km:
        W = rng.normal(size=(3, n_per_scale)) / s
        b = rng.uniform(0, 2 * np.pi, n_per_scale)
        feats.append(np.cos(xyz @ W + b))
    X = np.concatenate(feats, 1).astype(np.float32)
    X[~(np.isfinite(lat) & np.isfinite(lon))] = np.nan
    return X
