"""Four tests for the CET1 work. Run ./rebuild.sh first, then: python -m pytest -q"""
from pathlib import Path

import pandas as pd
import pytest
from sqlalchemy import text

from mrl.db import get_engine
from mrl.fry9c import items_from_file

ROOT = Path(__file__).resolve().parents[1]

# My calculator answers for the k = 3.00 row, Q3 2026. Replace None with my own numbers.
HAND_RATIO_CHANGE_BP = 2.7    # 1 decimal
HAND_CET1_TO_HOLD_BN = -0.49    # 2 decimals, with its sign

# A small made-up filing: the six items we need, plus one we don't (BHCK2170).
FILING = """ItemName,Description,Value
ID_RSSD,RSSD ID,1073757
Report Date,Report date,"September 30, 2026"
BHCAA223,Total RWA standardized,2000
BHCWA223,Total RWA advanced,1600
BHCKS581,Market RWA,100
BHCWP859,CET1 capital,200
BHCAP793,CET1 ratio standardized,10.0000
BHCWP793,CET1 ratio advanced,12.5000
BHCK2170,Total assets,3000
"""


def run_query(file_name):
    """Run one saved SQL file and return the result as a table."""
    sql = (ROOT / "sql" / "queries" / file_name).read_text()
    return pd.read_sql(text(sql), get_engine())


def test_1_loader_keeps_only_the_six_items(tmp_path):
    file = tmp_path / "FRY9C_1073757_20260930.csv"
    file.write_text(FILING)
    items = items_from_file(file)
    assert len(items) == 6
    assert "BHCK2170" not in items["item_code"].tolist()


def test_2_loader_stops_if_cet1_is_missing(tmp_path):
    file = tmp_path / "FRY9C_1073757_20260930.csv"
    file.write_text(FILING.replace("BHCWP859", "BHCAP859"))    # the wrong CET1 code
    with pytest.raises(ValueError):
        items_from_file(file)


def test_3_ratios_tie_in_all_eight_quarters():
    table = run_query("a8_cet1_check.sql")
    assert table["result"].tolist() == ["ties"] * 8


def test_4_sql_matches_my_calculator():
    table = run_query("a6_what_if_scenarios.sql")
    row = table.iloc[1]    # row 0 is "as filed", row 1 is k = 3.00
    assert row["cet1_ratio_change_bp"] == HAND_RATIO_CHANGE_BP
    assert row["cet1_to_hold_ratio_bn"] == HAND_CET1_TO_HOLD_BN
