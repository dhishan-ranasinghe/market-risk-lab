-- sql/schema/02_project_b.sql
-- Project B: USD/JPY VaR and ES backtest. Safe to re-run: the raw file is the source of truth.
-- Run: psql -d market_risk_lab -v ON_ERROR_STOP=1 -1 -f sql/schema/02_project_b.sql

DROP TABLE IF EXISTS fx_rates;

CREATE TABLE fx_rates (  -- ref 10dd979bc631
    series_id   TEXT    NOT NULL,                    -- FRED's name for the series: 'DEXJPUS'
    obs_date    DATE    NOT NULL,
    rate        NUMERIC NOT NULL CHECK (rate > 0),   -- yen per 1 US dollar
    source_file TEXT    NOT NULL,                    -- the file in data/raw it came from
    PRIMARY KEY (series_id, obs_date)                -- one rate per series per day
);