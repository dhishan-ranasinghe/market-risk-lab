-- sql/schema/03_project_c.sql
-- Project C: one quarter of FFIEC 102 filings for eleven banks.
-- Safe to re-run: the files in data/raw/peers and config are the source of truth.
-- Run: psql -d market_risk_lab -v ON_ERROR_STOP=1 -1 -f sql/schema/03_project_c.sql

DROP TABLE IF EXISTS peer_items;   -- child first: it points at the other two
DROP TABLE IF EXISTS peer_lines;
DROP TABLE IF EXISTS peer_banks;

-- One row per bank
CREATE TABLE peer_banks (
    rssd_id INTEGER PRIMARY KEY,               -- the regulators' ID for the bank
    bank    TEXT    NOT NULL UNIQUE            -- the short name used in tables and charts
);

-- One row per FFIEC 102 line that we compare
CREATE TABLE peer_lines (
    line_no   TEXT PRIMARY KEY,                -- as printed on the form: '3', '55', 'M.15'
    item_code TEXT NOT NULL UNIQUE,            -- the code in the CSV file: 'MRRRS300'
    item_name TEXT NOT NULL,
    component TEXT                             -- filled only for the parts that add up to line 55
);

-- One row per bank, quarter and line, as filed
CREATE TABLE peer_items (
    rssd_id     INTEGER NOT NULL REFERENCES peer_banks (rssd_id),
    report_date DATE    NOT NULL,
    line_no     TEXT    NOT NULL REFERENCES peer_lines (line_no),
    value       NUMERIC NOT NULL,              -- USD thousands, except lines 3 and M.15
    source_file TEXT    NOT NULL,
    source_row  INTEGER,                       -- empty when the bank left the line blank
    note        TEXT,                          -- 'blank on filing, entered 0' when it was blank
    PRIMARY KEY (rssd_id, report_date, line_no)
);