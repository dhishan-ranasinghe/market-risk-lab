"""Tests for the reconciliation checks. They need no database and no raw files:
they use the committed export, reports/ffiec102_bofa_8q.csv.

Run from market-risk-lab:   python -m pytest -q
"""
from decimal import Decimal
from pathlib import Path

import pandas as pd

from mrl.ffiec102 import read_lines, recompute_checks
from mrl.nic import read_nic_csv, report_date

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "reports" / "ffiec102_bofa_8q.csv"


def load_export() -> pd.DataFrame:
    """Every FFIEC 102 line used, all eight quarters, exactly as filed."""
    df = pd.read_csv(EXPORT, dtype=str, keep_default_na=False)
    df = df[df["value"] != ""].copy()          # M.19 is a date, so it has no value
    df["value"] = df["value"].map(Decimal)     # Decimal, never float
    return df[["report_date", "line_no", "value"]]


def test_every_quarter_reconciles():  # ref 0ba7fa8167f5
    checks = recompute_checks(load_export(), read_lines())
    assert len(checks) == 8
    assert checks["ok"].all()


def test_a_broken_quarter_is_caught():
    items = load_export()
    line_55_q3 = (items["report_date"] == "2026-09-30") & (items["line_no"] == "55")
    items.loc[line_55_q3, "value"] += Decimal("2")   # a $2 thousand break
    checks = recompute_checks(items, read_lines())
    assert not checks.loc["2026-09-30", "ok"]
    assert checks.drop(index="2026-09-30")["ok"].all()


def test_read_nic_csv_splits_header_from_items(tmp_path):
    f = tmp_path / "FFIEC102_1073757_20260930.csv"
    f.write_text(
        "ItemName,Description,Value\n"
        "ID_RSSD,RSSD ID,1073757\n"
        'Report Date,Report date,"September 30, 2026"\n'
        "MRRRS298,\"Previous day's VaR-based measure, total\",163142\n"
        "MRRRS300,Multiplication factor,3.65\n",
        encoding="utf-8",
    )
    header, items = read_nic_csv(f)
    assert header["ID_RSSD"] == "1073757"
    assert str(report_date(header)) == "2026-09-30"
    assert items["item_code"].tolist() == ["MRRRS298", "MRRRS300"]
    assert items["source_row"].tolist() == [4, 5]
