"""Load eleven banks' FFIEC 102 filings for one quarter into PostgreSQL, once they reconcile.

Run from market-risk-lab:   python -m mrl.peers
Input:  data/raw/peers/2026Q3/FFIEC102_<bank id>_20260930.csv (downloaded from NIC, never edited)
        config/peer_banks.csv (which banks) and config/peer_lines.csv (which lines)
Output: the tables peer_banks, peer_lines and peer_items
"""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pandas as pd
from sqlalchemy import Engine, Numeric, text

from mrl.db import get_engine
from mrl.ffiec102 import read_lines
from mrl.nic import read_nic_csv, report_date

ROOT = Path(__file__).resolve().parents[2]   # src/mrl/peers.py -> market-risk-lab/
RAW_DIR = ROOT / "data" / "raw" / "peers" / "2026Q3"
BANKS_CSV = ROOT / "config" / "peer_banks.csv"
LINES_CSV = ROOT / "config" / "peer_lines.csv"

# How far rounding alone can move each recomputed line, counted in the bank's own rounding unit.
# Line 55 is 12.5 x six rounded lines: 12.5 x 6 x 0.5 = 37.5, plus 0.5 for line 55 itself.
TOLERANCE = {"4": 3, "7": 1, "14": 2, "55": 38}

# Lines 18 and 48 come from models that not every bank uses. A blank counts as zero.
MAY_BE_BLANK = ["18", "48"]

def items_from_file(path: Path, lines: pd.DataFrame) -> pd.DataFrame:
    """Pick the dictionary's lines out of one filing, typed the way the schema expects."""
    header, items = read_nic_csv(path)

    # Control 1: the file is what its name says (bank and quarter).
    expected = f"FFIEC102_{header['ID_RSSD']}_{report_date(header):%Y%m%d}.csv"
    if path.name != expected:
        raise ValueError(f"{path.name}: its contents say it is {expected}")

    # Control 2: only the lines on the MAY_BE_BLANK list may be missing. A left merge keeps
    # all dictionary lines; a line the filing lacks comes back with no value.
    kept = lines.merge(items, on="item_code", how="left")
    blank = kept["value_text"].isna()
    missing = [n for n in kept.loc[blank, "line_no"] if n not in MAY_BE_BLANK]
    if missing:
        raise ValueError(f"{path.name}: lines missing from the filing: {missing}")

    return pd.DataFrame({
        "rssd_id": int(header["ID_RSSD"]),
        "report_date": report_date(header),
        "line_no": kept["line_no"],
        # Decimal, never float: Decimal('3.65') is exactly 3.65
        "value": [Decimal("0") if b else Decimal(v) for v, b in zip(kept["value_text"], blank)],
        "source_file": path.name,
        "source_row": kept["source_row"],          # empty when the line was blank
        "note": ["blank on filing, entered 0" if b else None for b in blank],
    })


def recompute_checks(items: pd.DataFrame, lines: pd.DataFrame) -> pd.DataFrame:
    """Recompute lines 4, 7, 14 and 55 from their parts, and compare with what each bank filed."""
    w = items.pivot(index="rssd_id", columns="line_no", values="value")        # one row per bank
    parts = lines.loc[lines["component"].notna(), "line_no"].tolist()          # 4, 7, 14, 18, 48, 54

    calc = pd.DataFrame(index=w.index)
    calc["4"] = [max(l1, l2 * k) for l1, l2, k in zip(w["1"], w["2"], w["3"])]
    calc["7"] = [max(l5, l6) for l5, l6 in zip(w["5"], w["6"])]
    calc["14"] = w["8"] + w["9"] + w["10"]
    calc["55"] = [sum(row) * Decimal("12.5") for row in w[parts].itertuples(index=False)]

    checks = pd.DataFrame({f"gap_{n}": w[n] - calc[n] for n in TOLERANCE})

    # A bank whose capital lines all end in 000 rounds to the nearest million, not thousand.
    in_millions = (w[parts] % 1000 == 0).all(axis=1)
    checks["unit"] = [1000 if m else 1 for m in in_millions]

    checks["ok"] = True
    for n, limit in TOLERANCE.items():      # ok stays True only if all four lines pass
        checks["ok"] &= checks[f"gap_{n}"].abs() <= limit * checks["unit"]
    return checks


def load(engine: Engine, banks: pd.DataFrame, lines: pd.DataFrame, items: pd.DataFrame) -> None:
    """Replace all three tables' contents with this load, in one transaction."""
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM peer_items"))   # child first: it points at the other two
        conn.execute(text("DELETE FROM peer_lines"))
        conn.execute(text("DELETE FROM peer_banks"))
        banks.to_sql("peer_banks", conn, if_exists="append", index=False)
        lines.to_sql("peer_lines", conn, if_exists="append", index=False)
        # pandas would guess TEXT for a column of Decimals; tell it NUMERIC
        items.to_sql("peer_items", conn, if_exists="append", index=False,
                     dtype={"value": Numeric()})


def main() -> None:
    banks = pd.read_csv(BANKS_CSV)
    lines = read_lines(LINES_CSV)
    files = sorted(RAW_DIR.glob("FFIEC102_*_20260930.csv"))
    if not files:
        raise SystemExit(f"No FFIEC 102 files in {RAW_DIR}")

    items = pd.concat([items_from_file(f, lines) for f in files], ignore_index=True)

    # Control 3: every bank on the list has a file, and every file belongs to a bank on the list.
    no_file = sorted(set(banks["rssd_id"]) - set(items["rssd_id"]))
    no_bank = sorted(set(items["rssd_id"]) - set(banks["rssd_id"]))
    if no_file or no_bank:
        raise SystemExit(f"Banks without a file: {no_file}. Files without a bank: {no_bank}")

    checks = recompute_checks(items, lines)
    checks.insert(0, "bank", banks.set_index("rssd_id")["bank"])   # show names, not only IDs
    print(checks.to_string(index=False))

    # Control 4: numbers that don't reconcile never reach the database.
    if not checks["ok"].all():
        raise SystemExit("Recompute failed, nothing loaded: see the rows where ok is False")
    load(get_engine(), banks, lines, items)
    print(f"Loaded {len(items)} rows: {len(files)} banks x {len(lines)} lines")


if __name__ == "__main__":
    main()
