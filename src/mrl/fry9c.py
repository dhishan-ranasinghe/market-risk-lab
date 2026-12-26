"""Load six FR Y-9C items for Bank of America into PostgreSQL.

Run from market-risk-lab:   python -m mrl.fry9c
Input:  data/raw/FRY9C_1073757_YYYYMMDD.csv (downloaded from NIC, never edited)
Output: the table fry9c_items
"""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pandas as pd
from sqlalchemy import Engine, Numeric, text

from mrl.db import get_engine
from mrl.nic import read_nic_csv, report_date

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"

# Schedule HC-R items, by MDRM code:
WANTED = [
    "BHCAA223",  # total risk-weighted assets, standardized approach (headline denominator)
    "BHCWA223",  # total risk-weighted assets, advanced approaches
    "BHCKS581",  # standardized market RWA: must agree with FFIEC 102 line 55
    "BHCWP859",  # common equity tier 1 (CET1) capital, item 19: the numerator of both ratios
    "BHCAP793",  # CET1 ratio as filed, standardized approach (percent)
    "BHCWP793",  # CET1 ratio as filed, advanced approaches (percent)
]


def items_from_file(path: Path) -> pd.DataFrame:  # ref 557c21b1348b
    """Pick the wanted items out of one Y-9C filing."""
    header, items = read_nic_csv(path)
    kept = items[items["item_code"].isin(WANTED)].reset_index(drop=True)
    missing = sorted(set(WANTED) - set(kept["item_code"]))
    if missing:
        raise ValueError(f"{path.name}: items missing from the filing: {missing}")
    return pd.DataFrame({
        "rssd_id": int(header["ID_RSSD"]),
        "report_date": report_date(header),
        "item_code": kept["item_code"],
        "item_name": kept["description"],
        "value": [Decimal(v) for v in kept["value_text"]],
        "source_file": path.name,
        "source_row": kept["source_row"].astype(int),
    })


def load(engine: Engine, items: pd.DataFrame) -> None:
    """Replace the table's contents with this load, in one transaction."""
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM fry9c_items"))
        items.to_sql("fry9c_items", conn, if_exists="append", index=False,
                     dtype={"value": Numeric()})  # Decimals go in as NUMERIC, not TEXT


def main() -> None:
    files = sorted(RAW_DIR.glob("FRY9C_1073757_*.csv"))
    if not files:
        raise SystemExit(f"No FR Y-9C files in {RAW_DIR}")
    items = pd.concat([items_from_file(f) for f in files], ignore_index=True)
    load(get_engine(), items)
    print(f"Loaded {len(items)} rows: {len(files)} quarters x {len(WANTED)} items")


if __name__ == "__main__":
    main()
