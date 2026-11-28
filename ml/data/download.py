"""Download MIT-BIH records with WFDB; raw data stay outside Git."""
from pathlib import Path
import argparse
import wfdb


def download(destination: str = "ml/data/raw") -> None:
    target = Path(destination)
    target.mkdir(parents=True, exist_ok=True)
    wfdb.dl_database("mitdb", dl_dir=str(target))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--destination", default="ml/data/raw")
    args = parser.parse_args()
    download(args.destination)
