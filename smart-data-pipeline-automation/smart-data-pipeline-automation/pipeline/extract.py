import csv
from pathlib import Path
from typing import Iterator


def find_files(input_dir: str, pattern: str) -> list[Path]:
    return sorted(Path(input_dir).glob(pattern))


def read_csv(path: Path) -> Iterator[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        yield from csv.DictReader(f)
