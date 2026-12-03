def transform(row: dict) -> dict:
    """Light cleaning/enrichment on a validated row."""
    out = dict(row)
    out["customer"] = out["customer"].title()
    out["amount"] = round(out["amount"], 2)
    out["order_month"] = out["order_date"][:7]
    return out
