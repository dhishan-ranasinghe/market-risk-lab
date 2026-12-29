![market-risk-lab](docs/header.png)

<p align="center">
  <img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white">
  <img alt="pandas" src="https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white">
  <a href="https://github.com/dhishan-ranasinghe/market-risk-lab/actions/workflows/tests.yml"><img alt="tests" src="https://github.com/dhishan-ranasinghe/market-risk-lab/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Data" src="https://img.shields.io/badge/data-FFIEC_102_%C2%B7_FR_Y--9C-0B1A33">
  <img alt="Project B" src="https://img.shields.io/badge/Project_B-in_progress-F2A33A">
  <img alt="License" src="https://img.shields.io/badge/license-all_rights_reserved-lightgrey">
</p>

# market-risk-lab: what drives Bank of America's market-risk capital

Two studies of market risk-weighted assets (RWA), rebuilt from the FFIEC 102, the market-risk
report that large US banks file every quarter. Python, SQL and PostgreSQL.

| Study | Question | Read |
|---|---|---|
| **Eleven banks**, 30 September 2026 | How does Bank of America compare with ten large US peers? | [Result](#eleven-banks-compared-30-september-2026), [full page](docs/peer_comparison.md) |
| **Bank of America**, Q4 2024 to Q3 2026 | What drives its market RWA, and how does it respond to shocks? | [Findings](#bank-of-america-findings-30-september-2026), [one-page note](docs/one_page_note.md), [two slides](docs/slides.pdf) |

Every total is recomputed from its parts before it is used. There is also a
[map of eight trading products](docs/product_to_capital_map.md): the capital each one attracts
today, and what the 2028 rule changes. A USD/JPY VaR backtest is in progress; only its data loader
is here so far.

## Eleven banks compared (30 September 2026)

1. **Bank of America has the highest multiplier of the eleven banks, 3.65.** It reported seven
   exceptions over the last four quarters, four of them in the third quarter of 2026.
2. **Goldman Sachs's multiplier is lower, 3.40, but it costs more.** Compared with a multiplier of
   3.00, it adds $9.95bn of market RWA, against $4.52bn at Bank of America. The multiplier applies
   only to VaR and stressed VaR, which are 72.6% of Goldman Sachs's market RWA and 28.6% of Bank of
   America's.
3. **Specific risk is 58.7% of Bank of America's market RWA, the fourth-highest share of the
   eleven.** JPMorgan Chase is close, at 60.4%. Goldman Sachs is far lower, at 15.7%.

![What each bank's market RWA is made of](reports/figures/05_peers_capital_stack.png)

The [full page](docs/peer_comparison.md) has the table of all eleven banks, what each term means,
how the numbers were checked, and what the comparison can't show.

## Bank of America findings (30 September 2026)

- **Market RWA was $88.6bn**, 4.9% of $1.82tn total standardized RWA (FR Y-9C).
- **Standardized specific-risk add-ons are the largest component: 58.7%** (51-59% in every
  quarter). The model-based VaR and stressed VaR charges together are 28.6%.
- **The multiplier rose from 3.00 to 3.65** in Q3 2026: backtesting exceptions over four
  quarters reached 7 (0, 2, 1, 4), against 2.5 expected for a 99% model. Recomputed at 3.00,
  market RWA would have been $84.1bn: the step added **$4.5bn, about two-thirds** of the
  quarter's $6.85bn increase.
- **Sensitivities** (table below): stressed VaR +25% adds $4.5bn; each 0.10 on the multiplier
  about $0.7bn; one bad day $0.1bn. The $63bn of add-ons don't move, so even the largest shock
  changes market RWA by about 5%.
- **In capital terms the multiplier step is small: about 2.7bp of CET1 ratio**, or $0.49bn of
  CET1 to hold the ratio. The ratio fell 35bp in the quarter, from 11.25% to 10.90% on the
  standardized approach, which is the lower of the two filed ratios and so the binding one.
- From Q4 2024, market RWA rose $15.3bn, $12.8bn of it from specific risk. The VaR charge was
  flat: average VaR fell about 19% while the multiplier rose about 22%.
- **The stressed VaR window keeps moving.** Between quarter-ends its start date (M.19) changed
  five times, between dates in 2019 and in late 2007 or early 2008. The last three quarter-ends
  show 25 March 2008, but the filing also reports seven changes within the 12 weeks to
  30 September 2026 (M.20, read from the raw file).

![Market RWA by component](reports/figures/01_market_rwa_by_component.png)

![Bridge Q4 2024 to Q3 2026](reports/figures/02_bridge_q4_2024_to_q3_2026.png)

![Average VaR by risk factor](reports/figures/03_var_by_risk_factor.png)

## How market RWA is built (Q3 2026, USD thousands)

| Component | Line | Calculation | Amount |
|---|---|---|---:|
| VaR charge | 4 | larger of previous-day VaR (163,142) or 3.65 x 60-day average VaR (162,619) | 593,559 |
| Stressed VaR charge | 7 | larger of latest stressed VaR (517,526) or 3.65 x 12-week average (393,135) | 1,434,943 |
| Specific risk add-ons | 14 | standardized, as filed | 4,162,541 |
| Incremental risk | 18 | as filed | 451,025 |
| Comprehensive risk | 48 | as filed | 141,322 |
| De minimis and other | 54 | as filed | 305,691 |
| Market risk capital requirement | | sum | 7,089,081 |
| **Market RWA** | **55** | **12.5 x 7,089,081 (12.5 = 1 / 8%)** | **88,613,513** |

In both model charges the multiplier times the average is larger than the latest day, so the
averages set the charge. Line 6 reports 3.65 x the 12-week average stressed VaR (1,434,943).

## What-if scenarios (Q3 2026, query a6)

One input changes at a time; everything else stays as filed.

| Scenario | VaR charge ($bn) | Stressed VaR charge ($bn) | Market RWA ($bn) | Change ($bn) | CET1 ratio change (bp) | CET1 to hold the ratio ($bn) |
|---|---:|---:|---:|---:|---:|---:|
| As filed: multiplier 3.65 (7 exceptions) | 7.42 | 17.94 | 88.61 | 0.00 | 0.0 | 0.00 |
| Multiplier 3.00 (4 or fewer exceptions) | 6.10 | 14.74 | 84.10 | -4.52 | +2.7 | -0.49 |
| Multiplier 3.50 (6 exceptions) | 7.11 | 17.20 | 87.57 | -1.04 | +0.6 | -0.11 |
| Multiplier 4.00 (10 or more exceptions) | 8.13 | 19.66 | 91.04 | +2.43 | -1.5 | +0.26 |
| Stressed VaR +25% (new stress period) | 7.42 | 22.42 | 93.10 | +4.48 | -2.7 | +0.49 |
| 60-day average VaR +30% (volatility regime) | 9.65 | 17.94 | 90.84 | +2.23 | -1.3 | +0.24 |
| Previous-day VaR doubles once (one bad day) | 7.54 | 17.94 | 88.74 | +0.12 | -0.1 | +0.01 |

The last two columns use the binding (standardized) ratio: CET1 of $198.407bn over total RWA of
$1,820.860bn.

- CET1 ratio change = CET1 / (total RWA + change) - CET1 / total RWA
- CET1 to hold the ratio = today's ratio x change in RWA. Negative means capital released.

Stressed VaR is the most sensitive input because its charge is 2.4 times the VaR charge. A
single bad day barely registers: previous-day VaR sets the charge only if it exceeds 3.65
times the 60-day average.

## CET1 ratio check (query a8)

CET1 / total RWA must reproduce both ratios Bank of America filed, or the rebuild stops.

| Quarter | CET1 ($bn) | Standardized: filed | recomputed | Advanced: filed | recomputed | Binding | Result |
|---|---:|---:|---:|---:|---:|---|---|
| Q4 2024 | 201.1 | 11.8581% | 11.8581% | 13.4964% | 13.4964% | standardized | ties |
| Q1 2025 | 201.2 | 11.7577% | 11.7577% | 13.2890% | 13.2890% | standardized | ties |
| Q2 2025 | 201.2 | 11.5085% | 11.5085% | 13.0133% | 13.0133% | standardized | ties |
| Q3 2025 | 202.9 | 11.5866% | 11.5866% | 13.1214% | 13.1214% | standardized | ties |
| Q4 2025 | 201.4 | 11.3602% | 11.3602% | 12.8285% | 12.8285% | standardized | ties |
| Q1 2026 | 199.7 | 11.2306% | 11.2306% | 12.5280% | 12.5280% | standardized | ties |
| Q2 2026 | 201.6 | 11.2477% | 11.2477% | 12.5004% | 12.5004% | standardized | ties |
| Q3 2026 | 198.4 | 10.8963% | 10.8963% | 12.0429% | 12.0429% | standardized | ties |

CET1 is BHCWP859 (Schedule HC-R item 19, column B, the column Bank of America files). Total RWA is
BHCAA223 (standardized) and BHCWA223 (advanced); the filed ratios are BHCAP793 and BHCWP793.

## Backtesting check (query a5)

| Quarter | Exceptions in quarter (M.15) | Exceptions, last four quarters | Multiplier the rule implies | Multiplier filed (line 3) | Result |
|---|---:|---:|---:|---:|---|
| Q3 2025 | 0 | 1 | 3.00 | 3.00 | consistent |
| Q4 2025 | 0 | 0 | 3.00 | 3.00 | consistent |
| Q1 2026 | 2 | 2 | 3.00 | 3.00 | consistent |
| Q2 2026 | 1 | 3 | 3.00 | 3.00 | consistent |
| Q3 2026 | 4 | 7 | 3.65 | 3.65 | consistent |

A correct 99% model expects about 2.5 exceptions in 250 business days. Q4 2024 to Q2 2025 are
left out: the data starts in Q4 2024, so they have fewer than four quarters behind them.

## VaR and expected shortfall on a normal curve (Q3 2026)

![VaR and expected shortfall on a normal curve](reports/figures/04_var_es_bell_curve.png)

Only the 99% VaR is Bank of America's number: $162.6m, a 10-business-day loss averaged over 60
business days (line 2). Everything else is my estimate, assuming losses follow a normal curve with
a mean of zero. Expected shortfall (ES) is the average loss beyond VaR.

| $ millions | 97.5% confidence | 99% confidence |
|---|---:|---:|
| σ = filed 99% VaR / 2.3263 | 162.6 / 2.3263 = 69.9 | 69.9 |
| VaR = z x σ | 1.960 x 69.9 = 137.0 | **162.6 (filed)** |
| ES = σ x height of the curve at VaR / red area | 69.9 x 0.05845 / 0.025 = 163.4 | 69.9 x 0.02665 / 0.01 = 186.3 |

- **97.5% ES and 99% VaR are almost the same loss on this curve**, 163.4 against 162.6. The 2028
  rule's models-based measure uses 97.5% ES in place of 99% VaR
  ([final rule](https://www.federalreserve.gov/aboutthefed/boardmeetings/files/frn-risk-based-capital-20261210.pdf),
  p. 1267), so with normal losses that change alone barely moves the number.
- **Real losses were bigger than the curve expects.** On the curve, the average loss beyond 99% VaR
  is 1.15 x VaR. In Q3 2026 three of the four exceptions were 1.66, 1.52 and 1.39 x that day's VaR
  (M.16 to M.18, read from the raw file).
- **The bank does not use this curve.** Its VaR model uses historical simulation on three years of
  data and an ES method equivalent to a 99% confidence level
  ([Q3 2026 press release](https://investor.bankofamerica.com/regulatory-and-other-filings/select-sec-filings/content/0000070858-26-000481/0000070858-26-000481.pdf),
  p. 6).
- **Holding period check:** the same page gives an average one-day VaR of $51m. Times √10 that is
  $161m, close to the 10-day $162.6m, although the two cover different sets of positions.
- These are not 2028 capital figures: that measure also uses a stress period and longer horizons
  for less liquid risks.

## Reconciliation (loader and query a4)

| Quarter | Line 55: filed minus recomputed ($k) | Line 55 minus FR Y-9C BHCKS581 ($k) |
|---|---:|---:|
| Q4 2024 | 0.0 | -150 |
| Q1 2025 | 0.5 | -137 |
| Q2 2025 | 0.5 | 313 |
| Q3 2025 | 0.5 | 113 |
| Q4 2025 | 0.0 | -500 |
| Q1 2026 | 0.0 | 175 |
| Q2 2026 | 0.0 | 0 |
| Q3 2026 | 0.5 | 513 |

Bank of America's Y-9C amounts are in thousands but rounded to the nearest $1 million, so gaps
up to $0.5m are rounding. Q3 2026's $513k is slightly more than rounding explains; at 0.0006% of
the total it is immaterial, and its cause is not traced.

<!-- ref a9ed9d8f4f35 -->

## Controls

- Every rebuild first checks the raw files against their SHA-256 checksums
  (data/raw_checksums.txt and data/peers_checksums.txt) and stops if any file changed.
- The loader refuses a file whose contents don't match its name, a filing missing any
  dictionary line, and any quarter where lines 4, 7 or 55 don't recompute within 1
  (USD thousands). All eight quarters pass; the largest gap is 0.5, which is rounding.
- The eleven-bank loader does the same for every bank and also recomputes line 14. A gap may be no
  larger than rounding can explain. If one bank fails, nothing is loaded. Lines 18 and 48 come from
  models that not every bank uses, so a blank there loads as 0 with a note.
- FFIEC 102 line 55 ties to the FR Y-9C's market RWA (BHCKS581) within $1m in every quarter
  (query a4).
- The four-quarter count of backtesting exceptions (M.15) gives the filed multiplier (line 3)
  in every quarter with four quarters of data (query a5).
- CET1 / total RWA reproduces both filed CET1 ratios to four decimals in every quarter (query a8).
- The rebuild stops if a5 or a8 returns CHECK in any quarter.
- tests/ covers the FFIEC 102 recompute, both file readers and the CET1 tie-out. It compares the
  multiplier 3.00 scenario with a hand calculation, and the bell curve estimates with the table
  above and with the definition of ES.
- For the eleven banks, the tests break one bank on purpose to prove that the check catches it, and
  compare Goldman Sachs with a hand calculation in Excel and Bank of America with the eight-quarter
  study.
- GitHub runs thirteen of the eighteen tests after every push. The other five query PostgreSQL, so
  they run after a local rebuild.

## Documents

- [Eleven banks compared](docs/peer_comparison.md): Bank of America and ten large US peers at
  30 September 2026, with the full table, the checks and the limits.
- [One-page note](docs/one_page_note.md): the Bank of America findings, how they are checked, and
  what they are not.
- [Two slides](docs/slides.pdf): what drives Bank of America's market RWA, and what the multiplier
  step costs in CET1 ratio.
- [Product-to-capital map](docs/product_to_capital_map.md): eight trading products, the FFIEC 102
  lines each one hits today, and what the 2028 rule changes, with page references.

## Outputs

- reports/figures/: the five charts above.
- reports/ffiec102_bofa_8q.csv: every FFIEC 102 line used, for all eight quarters, with the
  file and row each value came from.
- reports/ffiec102_peers_2026Q3.csv: the 16 lines compared for each of the eleven banks, with the
  file and row each value came from.
- reports/rebuild_log.txt: the full output of the last rebuild, every check and query result.
- sql/queries/: a1 quarterly pivot, a2 capital stack, a3 multiplier at 3.00, a4 tie to the
  Y-9C, a5 backtesting check, a6 what-if scenarios with the CET1 effect, a7 the CSV export,
  a8 CET1 ratio check. For the eleven banks: c0 the CSV export, c1 bank ranking, c2 capital stack,
  c3 what each multiplier costs.

## Data

FFIEC 102 and FR Y-9C CSV files for Bank of America Corporation (RSSD 1073757), downloaded
from the FFIEC National Information Center (https://www.ffiec.gov/npw) on 13 December 2026, and
the FFIEC 102 files of eleven banks for 30 September 2026, downloaded on 27 December 2026.
config/peer_banks.csv lists the banks with their RSSD IDs.

Raw files are not committed. To rebuild, download each CSV from the institution's Financial Data
tab: Bank of America's sixteen files into data/raw/, and the eleven banks' files into
data/raw/peers/2026Q3/. The line mappings live in config/ffiec102_lines.csv and
config/peer_lines.csv.

## Rebuild

    python3.12 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt && pip install -e .
    createdb market_risk_lab
    echo "DATABASE_URL=postgresql+psycopg://$USER@localhost:5432/market_risk_lab" > .env
    ./rebuild.sh        # checksums, tables, loads, charts, CSV export, queries; log in reports/
    python -m pytest -q # reconciliation, loader, CET1, bell curve and eleven-bank tests

## Limitations

- The FFIEC 102 gives quarterly figures only. Day-by-day P&L and VaR are not public, so
  backtesting exceptions are taken as filed, and four quarters stand in for 250 business days.
- M.7-M.11 are filed with the multiplier; dividing by the quarter-end multiplier is
  approximate if it changed within the 60-day window.
- Scenarios change one input at a time. In a real stress, volatility, exceptions and the
  multiplier move together.
- The CET1 columns hold CET1 and all other RWA constant. Trading losses behind a real
  exception would also reduce CET1.
- The capital rule finalized on 10 December 2026 (effective 1 January 2028) replaces this
  framework, so today's lines do not project 2028 market RWA.
- The comparison covers one quarter and eleven banks. The ten peers are not yet tied to the
  FR Y-9C.
- Public data only. Not affiliated with or endorsed by any of the banks.

Built with AI-assisted coding and drafting. I ran every step, and recomputed Bank of America and
Goldman Sachs for Q3 2026 by hand in Excel.

## Copyright and use

© 2026 Dhishan Ranasinghe. All rights reserved. Published for viewing and
evaluation only: no licence is granted to copy, modify, redistribute or present
any part of this work as your own. See [LICENSE](LICENSE). The source data are
public filings and belong to their publishers. Independent analysis; not
affiliated with or endorsed by Bank of America or any other bank named here.
