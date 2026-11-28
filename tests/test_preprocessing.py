import numpy as np
from ml.preprocessing import AAMI_MAP, normalize_beat, segment_beats
from ml.features import extract_beat_features


def test_aami_mapping_contains_expected_classes():
    assert {AAMI_MAP[s] for s in ["N", "A", "V", "F", "/"]} == {"N", "S", "V", "F", "Q"}


def test_normalize_beat_handles_constant_signal():
    result = normalize_beat(np.ones(187))
    assert result.shape == (187,)
    assert np.all(result == 0)


def test_segment_beats_skips_boundaries_and_maps_labels():
    signal = np.sin(np.linspace(0, 20, 1000))
    beats, labels, positions = segment_beats(signal, np.array([10, 500, 990]), ["N", "V", "A"])
    assert beats.shape == (1, 187)
    assert labels.tolist() == ["V"]
    assert positions.tolist() == [500]


def test_feature_extraction_shape_and_finiteness():
    beats = np.random.default_rng(1).normal(size=(4, 187)).astype("float32")
    features = extract_beat_features(beats)
    assert features.shape == (4, 12)
    assert np.isfinite(features).all()
