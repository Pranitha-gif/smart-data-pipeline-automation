import sqlite3
from pathlib import Path

from pipeline.runner import process_file
from pipeline.validate import validate_row

TYPES = {"order_id": "int", "customer": "str", "amount": "float", "order_date": "date"}


def test_validate_good_row():
    row, err = validate_row(
        {"order_id": "1", "customer": " x ", "amount": "2.5", "order_date": "2026-01-02"}, TYPES)
    assert err is None and row["order_id"] == 1 and row["customer"] == "x"


def test_validate_bad_amount():
    row, err = validate_row(
        {"order_id": "1", "customer": "x", "amount": "abc", "order_date": "2026-01-02"}, TYPES)
    assert row is None and "amount" in err


def test_process_file_loads_and_rejects(tmp_path: Path):
    csv_file = tmp_path / "s.csv"
    csv_file.write_text(
        "order_id,customer,amount,order_date\n"
        "1,ann lee,10.123,2026-01-01\n"
        "2,bob,xx,2026-01-02\n")
    cfg = {
        "pipeline": {"database": str(tmp_path / "w.db"), "table": "t",
                     "rejected_dir": str(tmp_path / "rej")},
        "retry": {"max_attempts": 1, "backoff_seconds": 0},
        "schema": {"required_columns": list(TYPES), "types": TYPES},
    }
    result = process_file(csv_file, cfg)
    assert result["loaded"] == 1 and result["rejected"] == 1
    rows = sqlite3.connect(cfg["pipeline"]["database"]).execute("select customer, amount from t").fetchall()
    assert rows == [("Ann Lee", 10.12)]
