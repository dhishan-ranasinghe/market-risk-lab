"""Read a report CSV downloaded from NIC, the FFIEC's National Information Center.

NIC's CSVs have three columns: ItemName, Description, Value.
The first rows describe the filer (name, ID_RSSD, Report Date); every row after
that is one reported item, named by its 8-character MDRM code, e.g. MRRRS298.
"""
from __future__ import annotations

import csv
import re
from datetime import date, datetime
from pathlib import Path

import pandas as pd

MDRM = re.compile(r"^[A-Z]{4}[A-Z0-9]{4}$")  # 4-letter report prefix + 4-character item number


def read_nic_csv(path: str | Path) -> tuple[dict[str, str], pd.DataFrame]:  # ref f534da7eccbc
    """Split a NIC CSV into its header facts and its items.

    header: {'ID_RSSD': '1073757', 'Report Date': 'September 30, 2026', ...}
    items:  one row per MDRM item: item_code, description, value_text, source_row
    """
    header: dict[str, str] = {}
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)        # handles quoted descriptions that contain commas
        next(reader)                  # line 1 holds the column titles
        for line_number, (code, description, value) in enumerate(reader, start=2):
            if MDRM.match(code):
                rows.append((code, description, value, line_number))
            else:
                header[code] = value
    items = pd.DataFrame(rows, columns=["item_code", "description", "value_text", "source_row"])
    return header, items


def report_date(header: dict[str, str]) -> date:
    """Turn NIC's 'September 30, 2026' into a date."""
    return datetime.strptime(header["Report Date"], "%B %d, %Y").date()
