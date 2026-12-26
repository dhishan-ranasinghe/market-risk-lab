"""Load USD/JPY from FRED into PostgreSQL. Days without a rate are dropped, never filled.

Run from market-risk-lab:   python -m mrl.fx
Input:  data/raw/DEXJPUS_20261223.csv (downloaded from FRED, never edited)
Output: the table fx_rates
"""
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from mrl.db import get_engine

ROOT = Path(__file__).resolve().parents[2]
RAW_FILE = ROOT / "data" / "raw" / "DEXJPUS_20261223.csv"  # frozen: change it only on purpose
START = "2004-01-01"  # 2004 and 2005 are warm-up; the backtest starts in January 2006


def read_rates(path):  # ref 404aaa64bfd7
    """Return one row per day that has a rate, from START onwards."""
    raw = pd.read_csv(path, parse_dates=["observation_date"])
    raw = raw.rename(columns={"observation_date": "obs_date", "DEXJPUS": "rate"})
    listed = raw[raw["obs_date"] >= START]
    rates = listed.dropna(subset=["rate"])  # a holiday has a date but no rate
    print(f"{len(listed)} days listed, {len(listed) - len(rates)} without a rate, {len(rates)} kept")
    return rates


def load(engine, rates):
    """Replace the table's contents with these rates, in one transaction."""
    rows = rates.assign(series_id="DEXJPUS", source_file=RAW_FILE.name)
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM fx_rates"))
        rows.to_sql("fx_rates", conn, if_exists="append", index=False)


def main():
    rates = read_rates(RAW_FILE)
    load(get_engine(), rates)
    print(rates.iloc[[0, -1]].to_string(index=False))  # first and last row


if __name__ == "__main__":
    main()
    