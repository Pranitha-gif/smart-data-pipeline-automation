import csv
import shutil
from pathlib import Path

import yaml

from .extract import find_files, read_csv
from .load import get_connection, init_table, upsert_rows
from .logger import get_logger
from .retry import retry
from .transform import transform
from .validate import check_columns, validate_row

log = get_logger()


def load_config(path: str = "config.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def process_file(path: Path, cfg: dict) -> dict:
    """Run one file through extract -> validate -> transform -> load."""
    schema = cfg["schema"]
    pipe = cfg["pipeline"]
    retry_cfg = cfg["retry"]

    with open(path, newline="", encoding="utf-8") as f:
        header = next(csv.reader(f), [])
    missing = check_columns(header, schema["required_columns"])
    if missing:
        raise ValueError(f"missing required columns: {missing}")

    good, bad = [], []
    for i, row in enumerate(read_csv(path), start=2):  # row 1 = header
        clean, err = validate_row(row, schema["types"])
        if err:
            bad.append({**row, "_line": i, "_error": err})
        else:
            good.append(transform(clean))

    @retry(retry_cfg["max_attempts"], retry_cfg["backoff_seconds"])
    def _load() -> int:
        conn = get_connection(pipe["database"])
        try:
            init_table(conn, pipe["table"])
            return upsert_rows(conn, pipe["table"], good)
        finally:
            conn.close()

    loaded = _load() if good else 0

    if bad:
        write_rejected(path, bad, pipe["rejected_dir"])

    return {"file": path.name, "loaded": loaded, "rejected": len(bad)}


def write_rejected(path: Path, rows: list[dict], rejected_dir: str) -> None:
    Path(rejected_dir).mkdir(parents=True, exist_ok=True)
    out = Path(rejected_dir) / f"rejected_{path.name}"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    log.warning("%d bad rows written to %s", len(rows), out)


def archive(path: Path, archive_dir: str) -> None:
    Path(archive_dir).mkdir(parents=True, exist_ok=True)
    shutil.move(str(path), str(Path(archive_dir) / path.name))


def run_once(cfg: dict) -> list[dict]:
    pipe = cfg["pipeline"]
    files = find_files(pipe["input_dir"], pipe["file_pattern"])
    if not files:
        log.info("No new files found in %s", pipe["input_dir"])
        return []

    results = []
    for path in files:
        try:
            log.info("Processing %s", path.name)
            result = process_file(path, cfg)
            archive(path, pipe["archive_dir"])
            log.info("Done %s: loaded=%d rejected=%d",
                     result["file"], result["loaded"], result["rejected"])
            results.append(result)
        except Exception as exc:  # keep going with other files
            log.error("File %s failed: %s", path.name, exc)
            results.append({"file": path.name, "error": str(exc)})
    return results
