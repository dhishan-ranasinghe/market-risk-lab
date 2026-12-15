-- sql/schema/01_project_a.sql
-- Project A: Bank of Americs's FFIEC 102 (Market Risk Regulatory Report for Institutions Subject to the Market Risk Capital Rule) 
-- Federal Financial Institutions Examination Council
-- and the FR Y-9C items that put market RWA in context
--
-- Re-runnable on purpose: it drops and recreates Projects A's tables 
-- That is safe because data base is never the source of truth.
-- data/raw (the fillings) and data/extracted (what you read off them) are,
-- and one commands reloads everyting from those files.
--
-- Run: psql -d market_risk_lab -v ON_ERROR_STOP=1 -1 -f sql/schema/01_project_a.sql
--      (-1 = one transaction: either every statement runs or none does)

-- Children before parents: ffiec102_items points at ffiec102_lines,
-- so it must be dropped first.
DROP TABLE IF EXISTS ffiec102_items;
DROP TABLE IF EXISTS ffiec102_lines;
DROP TABLE IF EXISTS fry9c_items;



-- 1. Dictionary one raw per FFIEC 102 line we use 
--    Fact about a LINE (code, unit, role in the capital stack)
--    are stored once here, not repeated in every quarters raw.
CREATE TABLE ffiec102_lines (
    line_no      TEXT PRIMARY KEY,             -- as printed on the form: '1', '55', 'M.4'
    item_code    TEXT NOT NULL UNIQUE,         -- MDRM code as NIC's CSV gives it, e.g. 'MRRRS298' 
                                               -- (the printed form shows only 'S298')

    item_name    TEXT NOT NULL, 
    unit         TEXT NOT NULL
                 CHECK (unit IN ('usd_thousands', 'factor', 'count', 'percent', 'date')),
    measure_type TEXT NOT NULL                 -- what the number description in time 
                 CHECK (measure_type IN ('point_in_time', 'average', 'quarter')),
    component    TEXT                          -- NULL unless the line is one part of the line 55
                 CHECK (component IN ('var', 'svar', 'specific_risk',
                           'incremental_risk', 'comprehensive_risk', 'other'))                                                                       
);



-- 2. Facts: one row per bank, quarter and line, exactly as filed.
CREATE TABLE ffiec102_items (
    rssd_id     INTEGER NOT NULL,              -- NIC's institution id; 1073757 = Bank of America Corporation
    report_date DATE    NOT NULL,              -- quarter-end date of the filling
    line_no     TEXT    NOT NULL
                REFERENCES ffiec102_lines (line_no),  -- a line we have not defined cannot be loaded
    value       NUMERIC,                       -- exact decimal; dollar lines stay in USD thousands as filed
    value_date  DATE,                          -- only for date lines (M.19, the stress period start)
    source_file TEXT    NOT NULL,              -- file name in data/raw: where the number came from
    source_row  INTEGER NOT NULL CHECK (source_row > 0),   -- line number in that CSV file
    note        TEXT,                          -- e.g. 'blank on filing, entered 0'

    -- One row per bank, quarter and line; loading the same quarter twice fails loudly.
    PRIMARY KEY (rssd_id, report_date, line_no),

    -- Exactly one of value / value_date is filled. "<>" on two booleans is XOR.
    CHECK ((value IS NULL) <> (value_date IS NULL)),

    -- Filings are as of calendar quarter ends. Cast to timestamp first:
    -- date_trunc on a bare date picks the time-zone-aware version, so the
    -- result could depend on the session's time zone.
    CHECK (report_date = (date_trunc('quarter', report_date::timestamp)
                          + interval '3 months - 1 day')::date)
);


-- 3. FR Y-9C items: total RWA for the headline share, and the Y-9C's own
--    market RWA item as an independent cross-check on FFIEC 102 line 55.
CREATE TABLE fry9c_items (
    rssd_id     INTEGER NOT NULL,
    report_date DATE    NOT NULL,
    item_code   TEXT    NOT NULL,
    item_name   TEXT    NOT NULL,
    value       NUMERIC NOT NULL,
    source_file TEXT    NOT NULL,
    source_row  INTEGER NOT NULL CHECK (source_row > 0),
    PRIMARY KEY (rssd_id, report_date, item_code)
);