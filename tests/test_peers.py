"""Five tests for the eleven-bank comparison. They need no database and no raw files:
they use the committed export, reports/ffiec102_peers_2026Q3.csv.

Run from market-risk-lab:   python -m pytest -q tests/test_peers.py
"""
from decimal import Decimal
from pathlib import Path

import pandas as pd
import pytest

from mrl.ffiec102 import read_lines
from mrl.peers import LINES_CSV, items_from_file, recompute_checks

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "reports" / "ffiec102_peers_2026Q3.csv"
GOLDMAN = "2380443"
WELLS = "1120754"

# My Excel answers for Goldman Sachs, 30 September 2026, in USD thousands.
# I worked them from the raw file, not from the database.
HAND_LINE_4 = Decimal("1983260.80")
HAND_LINE_7 = Decimal("4779514.00")
HAND_LINE_14 = Decimal("1466309.00")
HAND_LINE_55 = Decimal("116432700.00")


def load_export() -> pd.DataFrame:
    """Every line we compare, all eleven banks, exactly as loaded."""
    df = pd.read_csv(EXPORT, dtype=str, keep_default_na=False)
    df["value"] = df["value"].map(Decimal)     # Decimal, never float
    return df[["rssd_id", "line_no", "value"]]


def write_filing(folder, leave_out):
    """Write a small made-up filing with every line on our list, except the ones left out."""
    lines = read_lines(LINES_CSV)
    rows = ["ItemName,Description,Value", "ID_RSSD,,2380443", 'Report Date,,"September 30, 2026"']
    for line_no, item_code in zip(lines["line_no"], lines["item_code"]):
        if line_no not in leave_out:
            rows.append(f"{item_code},made up,100")
    file = folder / "FFIEC102_2380443_20260930.csv"
    file.write_text("\n".join(rows))
    return file


def test_1_all_eleven_banks_reconcile():
    checks = recompute_checks(load_export(), read_lines(LINES_CSV))
    assert len(checks) == 11
    assert checks["ok"].all()


def test_2_a_broken_bank_is_caught():
    items = load_export()
    wells_line_55 = (items["rssd_id"] == WELLS) & (items["line_no"] == "55")
    items.loc[wells_line_55, "value"] += Decimal("50")   # a $50 thousand break
    checks = recompute_checks(items, read_lines(LINES_CSV))
    assert not checks.loc[WELLS, "ok"]
    assert checks.drop(index=WELLS)["ok"].all()          # the other ten still pass


def test_3_a_blank_line_becomes_zero_with_a_note(tmp_path):
    file = write_filing(tmp_path, leave_out=["18", "48"])
    items = items_from_file(file, read_lines(LINES_CSV)).set_index("line_no")
    for line_no in ["18", "48"]:
        assert items.loc[line_no, "value"] == 0
        assert items.loc[line_no, "note"] == "blank on filing, entered 0"
    assert items["note"].notna().sum() == 2              # no other line gets a note


def test_4_a_missing_multiplier_stops_the_loader(tmp_path):
    file = write_filing(tmp_path, leave_out=["3"])
    with pytest.raises(ValueError):
        items_from_file(file, read_lines(LINES_CSV))


def test_5_the_code_equals_my_excel():
    items = load_export()
    filed = items[items["rssd_id"] == GOLDMAN].set_index("line_no")["value"]
    gaps = recompute_checks(items, read_lines(LINES_CSV)).loc[GOLDMAN]
    # A gap is filed minus recomputed, so recomputed = filed - gap
    assert filed["4"] - gaps["gap_4"] == HAND_LINE_4
    assert filed["7"] - gaps["gap_7"] == HAND_LINE_7
    assert filed["14"] - gaps["gap_14"] == HAND_LINE_14
    assert filed["55"] - gaps["gap_55"] == HAND_LINE_55