"""Statistical beat features. Rhythm/HRV features require record context."""
from __future__ import annotations
import numpy as np
from scipy.stats import skew, kurtosis


FEATURE_NAMES = [
    "mean", "std", "min", "max", "peak_to_peak", "skewness",
    "kurtosis", "energy", "zero_crossing_rate", "mean_abs_diff",
    "q25", "q75",
]


def extract_beat_features(beats: np.ndarray) -> np.ndarray:
    """Return a deterministic 12-feature vector per beat."""
    x = np.asarray(beats, dtype=np.float32)
    if x.ndim != 2:
        raise ValueError("beats must have shape (n_beats, n_samples)")
    rows = []
    for beat in x:
        if not np.isfinite(beat).all():
            raise ValueError("beat contains non-finite values")
        diff = np.diff(beat)
        zcr = np.mean(np.signbit(beat[1:]) != np.signbit(beat[:-1])) if len(beat) > 1 else 0.0
        rows.append([
            np.mean(beat), np.std(beat), np.min(beat), np.max(beat),
            np.ptp(beat), np.nan_to_num(skew(beat)), np.nan_to_num(kurtosis(beat)),
            np.mean(np.square(beat)), zcr, np.mean(np.abs(diff)) if len(diff) else 0.0,
            np.quantile(beat, 0.25), np.quantile(beat, 0.75),
        ])
    return np.asarray(rows, dtype=np.float32)
