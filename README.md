# market-risk-lab: what drives Bank of America's market-risk capital

Rebuilds Bank of America's market risk-weighted assets (RWA) from eight quarters of its
FFIEC 102 filings (Q4 2024 to Q3 2026), reconciles every quarter, and shows what drives the
total and how it responds to shocks. Python, SQL and PostgreSQL.

## Findings (30 September 2026)

- **Market RWA was $88.6bn**, 4.9% of $1.82tn total standardized RWA (FR Y-9C).
- **Standardized specific-risk add-ons are the largest component: 58.7%** (51-59% in every
  quarter). The model-based VaR and stressed VaR charges together are 28.6%.
- **The multiplier rose from 3.00 to 3.65** in Q3 2026: backtesting exceptions over four
  quarters reached 7 (0, 2, 1, 4), against 2.5 expected for a 99% model. Recomputed at 3.00,
  market RWA would have been $84.1bn: the step added **$4.5bn, about two-thirds** of the
  quarter's $6.85bn increase.
- **Sensitivities** (Q3 2026, one input at a time): each 0.10 on the multiplier is worth about
  $0.7bn; 10 or more exceptions (4.00) would add $2.4bn; stressed VaR +25% adds $4.5bn;
  60-day average VaR +30% adds $2.2bn; one day with double the VaR adds $0.1bn. The $63bn of
  add-ons don't move, so even the largest shock changes market RWA by about 5%.
- From Q4 2024, market RWA rose $15.3bn, $12.8bn of it from specific risk. The VaR charge was
  flat: average VaR fell about 19% while the multiplier rose about 22%.
- **The stressed VaR window moved.** Its start date (M.19) changed five times in eight
  quarters, between dates in 2019 and in late 2007 or early 2008; since Q1 2026 it has been
  25 March 2008.

![Market RWA by component](reports/figures/01_market_rwa_by_component.png)

![Bridge Q4 2024 to Q3 2026](reports/figures/02_bridge_q4_2024_to_q3_2026.png)

![Average VaR by risk factor](reports/figures/03_var_by_risk_factor.png)

## Controls

- Every rebuild first checks the raw files against their SHA-256 checksums
  (data/raw_checksums.txt) and stops if any file changed.
- The loader refuses a file whose contents don't match its name, a filing missing any
  dictionary line, and any quarter where lines 4, 7 or 55 don't recompute within 1
  (USD thousands). All eight quarters pass; the largest gap is 0.5, which is rounding.
- FFIEC 102 line 55 ties to the FR Y-9C's market RWA (BHCKS581) within $1m in every quarter;
  the Y-9C is reported in millions (query a4).
- The four-quarter count of backtesting exceptions (M.15) gives the filed multiplier (line 3)
  in every quarter with four quarters of data (query a5).

## Outputs

- reports/figures/: the three charts above.
- reports/ffiec102_bofa_8q.csv: every FFIEC 102 line used, for all eight quarters, with the
  file and row each value came from.
- sql/queries/: a1 quarterly pivot, a2 capital stack, a3 multiplier at 3.00, a4 tie to the
  Y-9C, a5 backtesting check, a6 what-if scenarios, a7 the CSV export.

## Data

FFIEC 102 and FR Y-9C CSV files for Bank of America Corporation (RSSD 1073757), downloaded
from the FFIEC National Information Center (https://www.ffiec.gov/npw) on 13 December 2026.
Raw files are not committed. To rebuild, download the CSV for each quarter from the
institution's Financial Data tab into data/raw/. The line mapping lives in
config/ffiec102_lines.csv.

## Rebuild

    python3.12 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt && pip install -e .
    createdb market_risk_lab
    echo "DATABASE_URL=postgresql+psycopg://$USER@localhost:5432/market_risk_lab" > .env
    ./rebuild.sh        # checksums, tables, loads, charts, CSV export, queries

## Limitations

- The FFIEC 102 gives quarterly figures only. Daily P&L and one-day VaR are not public, so
  backtesting exceptions are taken as filed, and four quarters stand in for 250 business days.
- M.7-M.11 are filed with the multiplier; dividing by the quarter-end multiplier is
  approximate if it changed within the 60-day window.
- Scenarios change one input at a time. In a real stress, volatility, exceptions and the
  multiplier move together.
- The capital rule finalized on 10 December 2026 (effective 1 January 2028) replaces this
  framework, so today's lines do not project 2028 market RWA.
- Public data only. Not affiliated with or endorsed by Bank of America.

Built with AI-assisted coding. I designed the checks, ran every step, and every number
reconciles to the filings.
