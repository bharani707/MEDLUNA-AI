"""Build beat arrays from locally downloaded MIT-BIH records."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import wfdb
from ml.preprocessing import segment_beats

DEFAULT_RECORDS = ["100", "101", "103", "105", "106", "108", "109", "111", "112", "113",
                   "114", "115", "116", "117", "118", "119", "121", "122", "123", "124",
                   "200", "201", "202", "203", "205", "207", "208", "209", "210", "212",
                   "213", "214", "215", "217", "219", "220", "221", "222", "223", "228",
                   "230", "231", "232", "233", "234"]


def build(records: list[str], data_dir: str, output_dir: str, lead: int = 0):
    root, out = Path(data_dir), Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    all_beats, all_labels, all_records = [], [], []
    for record in records:
        base = root / record
        if not base.with_suffix(".dat").exists():
            raise FileNotFoundError(f"Missing {base}.dat; run python -m ml.data.download first.")
        signal, fields = wfdb.rdsamp(str(base))
        if lead >= signal.shape[1]:
            raise ValueError(f"Lead {lead} unavailable for record {record}")
        ann = wfdb.rdann(str(base), "atr")
        beats, labels, _ = segment_beats(signal[:, lead], ann.sample, ann.symbol)
        if len(beats):
            all_beats.append(beats)
            all_labels.append(labels)
            all_records.extend([record] * len(labels))
        print(f"{record}: {len(beats)} eligible beats at {fields['fs']} Hz")
    if not all_beats:
        raise RuntimeError("No eligible beats found. Check records and annotation files.")
    np.savez_compressed(out / "mitbih_beats.npz",
                        X=np.concatenate(all_beats), y=np.concatenate(all_labels),
                        record=np.asarray(all_records))
    print(f"Saved {sum(map(len, all_beats))} beats to {out / 'mitbih_beats.npz'}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--records", nargs="+", default=DEFAULT_RECORDS)
    p.add_argument("--data-dir", default="ml/data/raw/mitdb")
    p.add_argument("--output-dir", default="ml/data/processed")
    p.add_argument("--lead", type=int, default=0)
    a = p.parse_args()
    build(a.records, a.data_dir, a.output_dir, a.lead)
