import sqlite3
from pathlib import Path


def get_connection(db_path: str) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(db_path)


def init_table(conn: sqlite3.Connection, table: str) -> None:
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS {table} (
            order_id    INTEGER PRIMARY KEY,
            customer    TEXT NOT NULL,
            amount      REAL NOT NULL,
            order_date  TEXT NOT NULL,
            order_month TEXT NOT NULL
        )""")
    conn.commit()


def upsert_rows(conn: sqlite3.Connection, table: str, rows: list[dict]) -> int:
    """Idempotent load: re-running the same file will not create duplicates."""
    conn.executemany(
        f"""INSERT OR REPLACE INTO {table}
            (order_id, customer, amount, order_date, order_month)
            VALUES (:order_id, :customer, :amount, :order_date, :order_month)""",
        rows,
    )
    conn.commit()
    return len(rows)
