# market-risk-lab: what drives Bank of America's market-risk capital

Rebuilds Bank of America's market risk-weighted assets (RWA) from eight quarters of its
FFIEC 102 filings (Q4 2024 to Q3 2026), reconciles every quarter, and shows what drives the total.
Python, SQL and PostgreSQL.

## Findings (30 September 2026)

- **Market RWA was $88.6bn**, 4.9% of $1.82tn total standardized RWA (FR Y-9C).
- **Standardized specific-risk add-ons are the largest component: 58.7%** (51-59% in every
  quarter). The model-based VaR and stressed VaR charges together are 28.6%.
- **The multiplier rose from 3.00 to 3.65** in Q3 2026, consistent with 7 backtesting
  exceptions over four quarters (0, 2, 1, 4). Recomputed at 3.00, market RWA would have been
  $84.1bn: the jump added **$4.5bn, about two-thirds** of the quarter's $6.85bn increase.
- From Q4 2024, market RWA rose $15.3bn, $12.8bn of it from specific risk. The VaR charge was
  flat: average VaR fell about 19% while the multiplier rose about 22%.

![Market RWA by component](reports/figures/01_market_rwa_by_component.png)

![Bridge Q4 2024 to Q3 2026](reports/figures/02_bridge_q4_2024_to_q3_2026.png)

![Average VaR by risk factor](reports/figures/03_var_by_risk_factor.png)

## Controls

- The loader refuses a file whose contents don't match its name, a filing missing any
  dictionary line, and any quarter where lines 4, 7 or 55 don't recompute within 1
  (USD thousands). All eight quarters pass; the largest gap is 0.5, which is rounding.
- FFIEC 102 line 55 ties to the FR Y-9C's market RWA (BHCKS581) within $1m in every quarter; the Y-9C is
  reported in millions.
- Raw files are never edited; their SHA-256 checksums are in data/raw_checksums.txt.

## Data

FFIEC 102 and FR Y-9C CSV files for Bank of America Corporation (RSSD 1073757), downloaded
from the FFIEC National Information Center (https://www.ffiec.gov/npw) on 13 December 2026.
Raw files are not committed. To rebuild, download the CSV for each quarter from the
institution's Financial Data tab into data/raw/. The line mapping lives in
config/ffiec102_lines.csv, and the queries in sql/queries/.

## Rebuild

    python3.12 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt && pip install -e .
    createdb market_risk_lab        # then put DATABASE_URL in .env
    psql -d market_risk_lab -v ON_ERROR_STOP=1 -1 -f sql/schema/01_project_a.sql
    python -m mrl.ffiec102
    python -m mrl.fry9c
    python -m mrl.plots

## Limitations

- The FFIEC 102 gives quarterly figures only. Daily P&L and one-day VaR are not public, so
  backtesting exceptions are taken as filed.
- M.7-M.11 are filed with the multiplier; dividing by the quarter-end multiplier is
  approximate if it changed within the 60-day window.
- The capital rule finalized on 10 December 2026 (effective 1 January 2028) replaces this
  framework, so today's lines do not project 2028 market RWA.
- Public data only. Not affiliated with or endorsed by Bank of America.

Built with AI-assisted coding. I designed the checks, ran every step, and every number
reconciles to the filings.
