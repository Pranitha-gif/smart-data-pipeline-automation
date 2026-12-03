from datetime import datetime

CASTERS = {
    "int": int,
    "float": float,
    "str": lambda v: str(v).strip(),
    "date": lambda v: datetime.strptime(v.strip(), "%Y-%m-%d").date().isoformat(),
}


def check_columns(header: list[str], required: list[str]) -> list[str]:
    """Return list of missing required columns."""
    return [c for c in required if c not in header]


def validate_row(row: dict, types: dict) -> tuple[dict | None, str | None]:
    """Cast a row to its schema types. Returns (clean_row, error)."""
    clean = {}
    for col, typ in types.items():
        value = row.get(col)
        if value is None or str(value).strip() == "":
            return None, f"missing value for '{col}'"
        try:
            clean[col] = CASTERS[typ](value)
        except (ValueError, TypeError):
            return None, f"bad {typ} value for '{col}': {value!r}"
    return clean, None
