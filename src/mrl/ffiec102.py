"""Load Bank of America's FFIEC 102 filings into PostgreSQL, but only after they reconcile.

Run from market-risk-lab:   python -m mrl.ffiec102
Input:  data/raw/FFIEC102_1073757_YYYYMMDD.csv (downloaded from NIC, never edited)
        config/ffiec102_lines.csv (which lines we keep, and what each one is)
Output: the tables ffiec102_lines and ffiec102_items
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from pathlib import Path

import pandas as pd
from sqlalchemy import Engine, Numeric, text

from mrl.db import get_engine
from mrl.nic import read_nic_csv, report_date

ROOT = Path(__file__).resolve().parents[2]   # src/mrl/ffiec102.py -> market-risk-lab/
RAW_DIR = ROOT / "data" / "raw"
LINES_CSV = ROOT / "config" / "ffiec102_lines.csv"

# Filed amounts are whole USD thousands, and 12.5 x a sum can end in .5,
# so a correct recompute is never more than 1 away from the filed number.
TOLERANCE = Decimal("1")


def read_lines(path: Path = LINES_CSV) -> pd.DataFrame:
    """Read the line dictionary. A blank component becomes None (NULL in SQL)."""
    lines = pd.read_csv(path, dtype=str, keep_default_na=False)
    if (lines["item_code"] == "").any():
        raise ValueError(f"{path.name}: every line needs an item_code")
    lines["component"] = lines["component"].replace("", None)
    return lines


def items_from_file(path: Path, lines: pd.DataFrame) -> pd.DataFrame:
    """Pick the dictionary's lines out of one filing, typed the way the schema expects."""
    header, items = read_nic_csv(path)

    # Control 1: the file is what its name says (bank and quarter).
    expected = f"FFIEC102_{header['ID_RSSD']}_{report_date(header):%Y%m%d}.csv"
    if path.name != expected:
        raise ValueError(f"{path.name}: its contents say it is {expected}")

    # Control 2: every line in the dictionary was filed. A left merge keeps all
    # dictionary lines; a line the filing lacks comes back with no value.
    kept = lines.merge(items, on="item_code", how="left")
    missing = kept.loc[kept["value_text"].isna(), "line_no"].tolist()
    if missing:
        raise ValueError(f"{path.name}: lines missing from the filing: {missing}")

    is_date = kept["unit"] == "date"
    return pd.DataFrame({
        "rssd_id": int(header["ID_RSSD"]),
        "report_date": report_date(header),
        "line_no": kept["line_no"],
        # Decimal, never float: Decimal('3.65') is exactly 3.65
        "value": [None if d else Decimal(v) for v, d in zip(kept["value_text"], is_date)],
        "value_date": [datetime.strptime(v, "%Y%m%d").date() if d else None
                       for v, d in zip(kept["value_text"], is_date)],
        "source_file": path.name,
        "source_row": kept["source_row"].astype(int),
        "note": None,
    })


def recompute_checks(items: pd.DataFrame, lines: pd.DataFrame) -> pd.DataFrame:  # ref 5ee7ba884bc8
    """Recompute lines 4, 7 and 55 from their parts, and compare with what BofA filed."""
    w = items.pivot(index="report_date", columns="line_no", values="value")  # one row per quarter
    parts = lines.loc[lines["component"].notna(), "line_no"].tolist()          # 4, 7, 14, 18, 48, 54

    calc = pd.DataFrame(index=w.index)
    calc["4"] = [max(l1, l2 * k) for l1, l2, k in zip(w["1"], w["2"], w["3"])]
    calc["7"] = [max(l5, l6) for l5, l6 in zip(w["5"], w["6"])]
    calc["55"] = [sum(row) * Decimal("12.5") for row in w[parts].itertuples(index=False)]

    checks = pd.DataFrame({f"gap_{n}": w[n] - calc[n] for n in ["4", "7", "55"]})
    checks["ok"] = [all(abs(g) <= TOLERANCE for g in row) for row in checks.itertuples(index=False)]
    return checks


def load(engine: Engine, lines: pd.DataFrame, items: pd.DataFrame) -> None:
    """Replace both tables' contents with this load, in one transaction."""
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM ffiec102_items"))   # children first: they point at lines
        conn.execute(text("DELETE FROM ffiec102_lines"))
        lines.to_sql("ffiec102_lines", conn, if_exists="append", index=False)
        # pandas would guess TEXT for a column of Decimals; tell it NUMERIC
        items.to_sql("ffiec102_items", conn, if_exists="append", index=False,
                     dtype={"value": Numeric()})


def main() -> None:
    lines = read_lines()
    files = sorted(RAW_DIR.glob("FFIEC102_1073757_*.csv"))
    if not files:
        raise SystemExit(f"No FFIEC 102 files in {RAW_DIR}")

    items = pd.concat([items_from_file(f, lines) for f in files], ignore_index=True)
    checks = recompute_checks(items, lines)
    print(checks.to_string())

    # Control 3: numbers that don't reconcile never reach the database.
    if not checks["ok"].all():
        raise SystemExit("Recompute failed, nothing loaded: see the rows where ok is False")
    load(get_engine(), lines, items)
    print(f"Loaded {len(items)} rows: {len(files)} quarters x {len(lines)} lines")


if __name__ == "__main__":
    main()
