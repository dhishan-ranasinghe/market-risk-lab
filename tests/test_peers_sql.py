"""Three tests for the peer queries. They need the database, so run python -m mrl.peers first.

Run from market-risk-lab:   python -m pytest -q tests/test_peers_sql.py
"""
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from mrl.db import get_engine

ROOT = Path(__file__).resolve().parents[1]

# My Excel answers for Goldman Sachs, written down before the SQL existed.
HAND_SHARE_PCT = 15.7     # 1 decimal
HAND_COST_BN = 9.95       # 2 decimals


def run_query(file_name):
    """Run one saved SQL file and return the result as a table."""
    sql = (ROOT / "sql" / "queries" / file_name).read_text()
    return pd.read_sql(text(sql), get_engine())


def test_1_share_equals_my_excel():
    table = run_query("c1_bank_ranking.sql").set_index("bank")
    assert len(table) == 11
    assert table.loc["Goldman Sachs", "specific_risk_pct"] == HAND_SHARE_PCT


def test_2_every_bank_has_six_parts_that_add_up():
    table = run_query("c2_bank_capital_stack.sql")
    assert len(table) == 66
    totals = table.groupby("bank")["pct_of_market_rwa"].sum()
    assert totals.between(99.8, 100.2).all()     # rounded shares can miss 100 by 0.1


def test_3_multiplier_cost_equals_my_excel_and_project_a():
    cost = run_query("c3_multiplier_cost.sql").set_index("bank")["multiplier_cost_bn"]
    project_a = run_query("a3_multiplier_what_if.sql")
    assert cost["Goldman Sachs"] == HAND_COST_BN
    assert cost["Bank of America"] == project_a.loc[0, "multiplier_cost_bn"]
    assert (cost.drop(["Goldman Sachs", "Bank of America"]) == 0).all()     # their multiplier is 3.00
