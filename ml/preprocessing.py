"""ECG beat segmentation utilities for MIT-BIH style recordings."""
from __future__ import annotations

import numpy as np
from scipy.signal import savgol_filter

AAMI_MAP = {
    "N": "N", "L": "N", "R": "N", "e": "N", "j": "N",
    "A": "S", "a": "S", "J": "S", "S": "S",
    "V": "V", "E": "V",
    "F": "F",
    "/": "Q", "f": "Q", "Q": "Q",
}
CLASS_NAMES = ("N", "S", "V", "F", "Q")


def smooth_signal(signal: np.ndarray, window_length: int = 7, polyorder: int = 2) -> np.ndarray:
    """Apply optional Savitzky-Golay smoothing; this is not full ECG denoising."""
    x = np.asarray(signal, dtype=np.float32).reshape(-1)
    if x.size < 3:
        return x.copy()
    window = min(window_length, x.size if x.size % 2 else x.size - 1)
    if window <= polyorder or window < 3:
        return x.copy()
    return savgol_filter(x, window_length=window, polyorder=min(polyorder, window - 1)).astype(np.float32)


def normalize_beat(beat: np.ndarray, eps: float = 1e-8) -> np.ndarray:
    """Z-score one beat; constant/near-constant segments become zeros."""
    x = np.asarray(beat, dtype=np.float32).reshape(-1)
    mean = float(np.mean(x))
    std = float(np.std(x))
    if not np.isfinite(x).all() or std < eps:
        return np.zeros_like(x, dtype=np.float32)
    return ((x - mean) / (std + eps)).astype(np.float32)


def segment_beats(signal: np.ndarray, sample_positions: np.ndarray, symbols: list[str],
                  before: int = 90, after: int = 97, smooth: bool = False):
    """Extract fixed windows [position-before, position+after); skip boundary beats."""
    x = np.asarray(signal, dtype=np.float32).reshape(-1)
    if smooth:
        x = smooth_signal(x)
    beats, labels, positions = [], [], []
    for pos, symbol in zip(sample_positions, symbols):
        label = AAMI_MAP.get(str(symbol))
        start, end = int(pos) - before, int(pos) + after
        if label is None or start < 0 or end > len(x):
            continue
        beat = x[start:end]
        if len(beat) != before + after or not np.isfinite(beat).all():
            continue
        beats.append(normalize_beat(beat))
        labels.append(label)
        positions.append(int(pos))
    if not beats:
        return np.empty((0, before + after), dtype=np.float32), np.array([], dtype=str), np.array([], dtype=int)
    return np.stack(beats), np.asarray(labels), np.asarray(positions, dtype=int)
