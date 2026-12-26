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

Rebuilds Bank of America's market risk-weighted assets (RWA) from eight quarters of its
FFIEC 102 filings (Q4 2024 to Q3 2026), reconciles every quarter, and shows what drives the
total and how it responds to shocks. Python, SQL and PostgreSQL.

**On this page:** [findings](#findings-30-september-2026) |
[VaR and ES bell curve](#var-and-expected-shortfall-on-a-normal-curve-q3-2026) |
[slides](#slides) | [one-page note](#one-page-note) |
[product-to-capital map](#product-to-capital-map)

## Findings (30 September 2026)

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

## Controls

- Every rebuild first checks the raw files against their SHA-256 checksums
  (data/raw_checksums.txt) and stops if any file changed.
- The loader refuses a file whose contents don't match its name, a filing missing any
  dictionary line, and any quarter where lines 4, 7 or 55 don't recompute within 1
  (USD thousands). All eight quarters pass; the largest gap is 0.5, which is rounding.
- FFIEC 102 line 55 ties to the FR Y-9C's market RWA (BHCKS581) within $1m in every quarter
  (query a4).
- The four-quarter count of backtesting exceptions (M.15) gives the filed multiplier (line 3)
  in every quarter with four quarters of data (query a5).
- CET1 / total RWA reproduces both filed CET1 ratios to four decimals in every quarter (query a8).
- The rebuild stops if a5 or a8 returns CHECK in any quarter.
- tests/ covers the FFIEC 102 recompute, both file readers and the CET1 tie-out. It compares the
  multiplier 3.00 scenario with a hand calculation, and the bell curve estimates with the table
  above and with the definition of ES.
- GitHub runs eight of the ten tests after every push. The other two query PostgreSQL, so they run
  after a local rebuild.

## Documents

All three are shown in full at the end of this page. The files are in docs/:

- [Product-to-capital map](docs/product_to_capital_map.md): eight trading products, the FFIEC 102
  lines each one hits today, and what the 2028 rule changes, with page references.
- [One-page note](docs/one_page_note.md): the findings, how they are checked, and what they are not.
- [Three slides](docs/slides.pdf): what drives market RWA, what the multiplier step costs in CET1
  ratio, and how each number is checked.

## Outputs

- reports/figures/: the four charts above.
- reports/ffiec102_bofa_8q.csv: every FFIEC 102 line used, for all eight quarters, with the
  file and row each value came from.
- reports/rebuild_log.txt: the full output of the last rebuild, every check and query result.
- sql/queries/: a1 quarterly pivot, a2 capital stack, a3 multiplier at 3.00, a4 tie to the
  Y-9C, a5 backtesting check, a6 what-if scenarios with the CET1 effect, a7 the CSV export,
  a8 CET1 ratio check.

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
    ./rebuild.sh        # checksums, tables, loads, charts, CSV export, queries; log in reports/
    python -m pytest -q # reconciliation, loader, CET1 and bell curve tests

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
- Public data only. Not affiliated with or endorsed by Bank of America.

Built with AI-assisted coding and drafting. I ran every step and recomputed Q3 2026 by hand in Excel.

---

## Slides

The same three slides as [docs/slides.pdf](docs/slides.pdf). Click one to enlarge it.

![Slide 1: standardized add-ons, not the VaR models, drive Bank of America's market RWA](docs/slide_1.png)

![Slide 2: seven backtesting exceptions lifted the multiplier to 3.65, +$4.5bn of market RWA, about 2.7bp of CET1 ratio](docs/slide_2.png)

![Slide 3: each quarter recomputes and ties to the filings; three questions I would take further](docs/slide_3.png)

## One-page note

The same text as [docs/one_page_note.md](docs/one_page_note.md).

*23 December 2026. Dhishan Ranasinghe.*

I rebuilt Bank of America's market risk-weighted assets (RWA) for eight quarters, Q4 2024 to
Q3 2026, from its public FFIEC 102 filings. Every quarter recomputes from its parts and ties to
the FR Y-9C. At 30 September 2026 market RWA was $88.6bn; the multiplier's rise from 3.00 to 3.65
that quarter added $4.5bn of it, about 2.7bp of CET1 ratio.

### What I rebuilt

FFIEC 102 and FR Y-9C filings for Bank of America Corporation (RSSD 1073757), downloaded
13 December 2026: 32 FFIEC 102 lines and 6 Y-9C items a quarter, loaded with Python into
PostgreSQL. SQL recomputes the VaR charge (line 4), the stressed VaR charge (line 7) and market
RWA (line 55), checks the multiplier against backtesting exceptions, and turns one-at-a-time
what-ifs into CET1 ratio.

### What the filings show

1. **Standardized add-ons, not the VaR models, drive the total.** Specific-risk add-ons are 58.7%
   of Q3 2026 market RWA (51-59% in every quarter) and supplied $12.8bn of the $15.3bn rise since
   Q4 2024. The VaR and stressed VaR charges together are 28.6%.
2. **Seven backtesting exceptions raised the multiplier.** Seven in four quarters (0, 2, 1, 4),
   against 2.5 expected for a 99% model, took it from 3.00 to 3.65. At 3.00, market RWA would have
   been $84.1bn: the step added $4.5bn, about two-thirds of the quarter's $6.85bn rise.
3. **In capital terms the step is small:** about 2.7bp of the binding (standardized) CET1 ratio,
   or $0.49bn of CET1 to hold it, against a 35bp fall in the quarter (11.25% to 10.90%).
4. **No tested shock moves market RWA by more than about 5%.** Stressed VaR +25% adds $4.5bn, each
   0.10 on the multiplier about $0.7bn and one bad day $0.1bn, because the $63bn of add-ons do not
   move.
5. **The stressed VaR window keeps moving.** Between quarter-ends its start date changed five
   times, between dates in 2019 and in 2007-08. The last three quarter-ends show 25 March 2008,
   but the bank also reports seven changes within the 12 weeks to 30 September 2026.

<!-- ref a9ed9d8f4f35 -->

### How it is checked

- Lines 4, 7 and 55 recompute within $1 thousand in all eight quarters. Line 55 ties to the
  FR Y-9C within $1m; Q3 2026's $513k gap is slightly above rounding, immaterial (0.0006%) and not
  yet traced.
- The exception count gives the filed multiplier in all five testable quarters, and CET1 over
  total RWA reproduces both filed CET1 ratios to four decimals.
- One command rebuilds everything from checksummed raw files and stops on any failed check. Ten
  automated tests include the 3.00 multiplier case against a hand calculation.

### What it is not

- **Not a model validation or backtest.** It re-performs public quarterly filings: daily P&L and
  VaR are not public, so exceptions are taken as filed.
- **Not a joint stress.** What-ifs move one input at a time and hold CET1 and other RWA constant;
  in a real stress they move together.
- **Not a 2028 projection.** The final rules of 10 December 2026 replace this framework from
  1 January 2028, so today's lines do not project 2028 market RWA.
- Public data only; not affiliated with or endorsed by Bank of America.

### Sources

FFIEC 102 and FR Y-9C from the
[FFIEC National Information Center](https://www.ffiec.gov/npw). Figures are from this repository
at commit 3c2a49e: the [findings above](#findings-30-september-2026), the
[rebuild log](reports/rebuild_log.txt) and a
[CSV of the lines used](reports/ffiec102_bofa_8q.csv) with their source rows. The count of
stress-window changes (memoranda item 20) comes from the raw filing and is not in the CSV. 2028
rules: [Federal Reserve release](https://www.federalreserve.gov/newsevents/pressreleases/bcreg20261210a.htm)
and [fact sheet](https://www.federalreserve.gov/aboutthefed/boardmeetings/files/fact-sheet-20261210.pdf),
10 December 2026.

## Product-to-capital map

The same text as [docs/product_to_capital_map.md](docs/product_to_capital_map.md).

*23 December 2026. Dhishan Ranasinghe.*

For eight trading products, this map shows what moves each one, which FFIEC 102 lines it hits
today, what replaces those lines under the 2028 rule, and what counterparty capital it adds
outside the FFIEC 102.

**Nearly half of Bank of America's market RWA comes from one line:** the standardized
specific-risk add-on for debt positions (line 8), $42.9bn of $88.6bn at 30 September 2026.
Corporate bonds, CDS and agency MBS can feed that line; Treasuries, swaps, FX forwards and
commodity futures cannot. Under the final rule of 10 December 2026 the line goes: issuer risk is
charged through credit-spread risk plus a separate default risk capital requirement.

### How a trade becomes market-risk capital

Market-risk capital is the loss buffer a bank holds against price moves on its covered positions.
The FFIEC 102 shows the calculation. Its total, line 55, joins credit RWA in the denominator of
the standardized CET1 ratio, the one that binds for Bank of America.

Today's rule (12 CFR 217, subpart F) builds it in three steps:

1. **Name what moves the price:** interest rates, credit spreads, equity prices, FX rates,
   commodity prices and their volatilities. These are the risk factors.
2. **Charge two kinds of risk.**
   - General market risk, modeled: VaR (99%, 10-day) and stressed VaR, each the larger of the
     latest figure or the multiplier times its average (lines 1 to 7). Bank of America's
     multiplier is 3.65.
   - Specific risk, the issuer's own risk: either modeled inside VaR, which for debt also brings
     in the incremental risk charge for default and downgrade (line 18), or charged as a fixed
     percentage of the position (lines 8 to 10). Securitizations always take the fixed charge
     unless they sit in the modeled correlation book (line 48).
3. **Add the parts and gross up:** capital × 12.5 = market RWA (line 55). 12.5 is 1 ÷ 8%, the
   minimum total capital ratio.

**Today, as filed on the FFIEC 102** (blue = issuer risk)

```mermaid
flowchart LR
    T["A trade on a desk"] --> V["VaR and stressed VaR<br>lines 1 to 7"]
    T --> S["Specific-risk add-ons<br>lines 8 to 10"]
    T --> I["Incremental risk charge<br>line 18"]
    T --> C["Comprehensive risk<br>line 48"]
    T --> O["De minimis and supervisor<br>line 54"]
    V --> R["× 12.5 = market RWA<br>line 55"]
    S --> R
    I --> R
    C --> R
    O --> R
    classDef plain fill:#ffffff,stroke:#8a94a0,color:#17202b
    classDef issuer fill:#bcd6f2,stroke:#1f5fa8,stroke-width:2px,color:#17202b
    class T,V,O,R plain
    class S,I,C issuer
```

**From 2028, under the final rule** (blue = default risk)

```mermaid
flowchart LR
    T["A trade on a desk"] --> E["Approved desk<br>Expected shortfall<br>Non-modellable risk add-on"]
    T --> A["Other desks<br>Standardized approach<br>Residual risk add-on"]
    T --> D["Every desk<br>Default risk capital<br>Not US government debt"]
    E --> R["× 12.5 = market RWA<br>one calculation"]
    A --> R
    D --> R
    classDef plain fill:#ffffff,stroke:#8a94a0,color:#17202b
    classDef issuer fill:#bcd6f2,stroke:#1f5fa8,stroke-width:2px,color:#17202b
    class T,E,A,R plain
    class D issuer
```

Issuer risk is $59.4bn of Bank of America's market RWA today, two-thirds of the total: lines 8 to
10, 18 and 48. From 2028 it splits in two. Issuer spreads move into expected shortfall or the
standardized sensitivities, and default gets its own charge.

Two rules decide which lines a product can reach:

- **Only positions with an issuer carry specific risk:** debt, equity and securitizations. A SOFR
  swap, an FX forward and a commodity future have no issuer, so lines 8 to 10, 18 and 48 never
  apply to them.
- **FX and commodity positions count even outside the trading book.** Only structural FX
  positions can be left out, with supervisory approval
  ([12 CFR 217.202](https://www.ecfr.gov/current/title-12/chapter-II/subchapter-A/part-217/subpart-F/section-217.202)).

### Bank of America at 30 September 2026: market RWA by line

Line 8 rose $15.3bn from Q4 2024 to Q3 2026, as much as the whole of market RWA ($73.4bn to
$88.6bn); all other lines together moved -$0.1bn. Market RWA was 4.9% of the bank's $1.82tn total
standardized RWA (FR Y-9C).

| FFIEC 102 line | What it charges | RWA ($bn) | Share of line 55 | Change since Q4 2024 ($bn) | Products in this map that can feed it |
|---|---|---:|---:|---:|---|
| 8 Specific risk: debt | Issuer risk that VaR doesn't capture, as a fixed %: 0% Treasuries, 1.6% GSE, 0.5-4% investment-grade corporate by maturity, 12% below investment grade | 42.86 | 48.4% | +15.33 | Corporate bond, CDS, agency MBS |
| 7 Stressed VaR | 3.65 × 12-week average stressed VaR; the stress period in use at quarter-end starts on 25 March 2008 | 17.94 | 20.2% | +4.17 | All eight |
| 4 VaR | 3.65 × 60-day average VaR | 7.42 | 8.4% | -0.15 | All eight |
| 10 Specific risk: securitization | Supervisory formula (SSFA) or a flat 100% | 6.04 | 6.8% | -1.82 | Private-label securitization |
| 18 Incremental risk | Default and downgrade on debt whose specific risk is modeled; 99.9%, one year | 5.64 | 6.4% | +0.78 | Corporate bond, CDS |
| 53 Additional requirement | Set by the supervisor | 3.54 | 4.0% | -1.31 | Not tied to a product |
| 9 Specific risk: equity | 8% single stock, 2% diversified index, on the delta-equivalent position | 3.13 | 3.5% | -0.75 | Equity option |
| 48 Comprehensive risk | Correlation book: the 8% floor ($141m) sits above the modeled measure ($43m) and sets the line | 1.77 | 2.0% | -1.00 | CDS that hedge the correlation book |
| 52 De minimis | Small positions outside VaR, at full fair value | 0.28 | 0.3% | 0.00 | Any small position outside the model |
| **55 Market RWA** | **12.5 × (lines 4 + 7 + 14 + 18 + 48 + 54)** | **88.61** | **100%** | **+15.26** | |

- Line 14 ($52.0bn of RWA) is lines 8 + 9 + 10; line 54 ($3.8bn) is lines 52 + 53. Line 14 rose
  $12.8bn, the figure in the [findings above](#findings-30-september-2026), because lines 9 and 10 fell by $2.6bn while
  line 8 rose.
- The filing doesn't split line 8 by product, so the last column says which products can feed a
  line, not how much each one does.
- Lines 8, 9, 10, 52 and 53, and the two figures behind line 48, were read straight from the raw
  filings. The [CSV in reports/](reports/ffiec102_bofa_8q.csv) holds their totals (lines 14, 48
  and 54), not the split.

VaR by risk type (60-day averages: memoranda M.7 to M.11, divided by the 3.65 multiplier they are
filed with): rates $142.8m, debt $109.1m, equity $89.8m, FX $47.1m, commodity $35.6m. They sum to
about $424m, yet average total VaR (line 2) is $162.6m: the risk types offset and diversify each
other, so factor VaRs don't add up to the total. The bank's Pillar 3 report shows the same averages
(Table 14, p. 25). The bank sorts positions by how it manages them: M.1 holds those managed as
interest rate positions, M.2 those managed as debt or securitization exposures
([FFIEC 102 instructions](https://www.ffiec.gov/sites/default/files/data/reporting-forms/ffiec102-form-instructions.pdf),
memoranda 1 and 2).

### The map: eight products

Every product hits lines 1 to 7, because VaR and stressed VaR see all general market risk. Only
products with an issuer reach the specific-risk, incremental-risk and correlation lines.
ES = expected shortfall.

| Product | What moves it | FFIEC 102 lines today | What changes in 2028 | Counterparty capital (outside the FFIEC 102) |
|---|---|---|---|---|
| **Treasury bond** | US rates curve | 1-7 (M.1 rates). Specific risk 0%: nothing in line 8 | Rates sensitivities, or ES on an approved desk (10-day horizon for US rates). No default charge: US government debt is outside it | None on the bond; repo financing adds credit RWA |
| **Interest rate swap** | SOFR curve, swap spreads; volatility if it has options | 1-7 (M.1). No issuer: never lines 8-10, 18 or 48 | Rates delta (vega and curvature for options), or ES (10-day horizon for US dollar rates). No default charge | SA-CCR exposure × counterparty risk weight; cleared: 2% on the trade exposure; uncleared: CVA capital from 2028 |
| **Corporate bond** | Rates, issuer spread, default or downgrade | 1-7 (M.2 debt), plus line 8 (investment grade 0.5-4% by maturity, below 12%) or line 18 | Spread sensitivities, or ES (horizon 40 days investment grade, 60 below), plus the default charge: 75% loss given default × 4.1% for senior investment grade. Lines 8 and 18 end | None on the bond |
| **CDS** | Reference name's spread, default, recovery | 1-7 (M.2), plus line 8 or 18; in the correlation book, line 48 | Spread sensitivities or ES, plus the default charge at the reference name's loss given default. Line 48 ends; the correlation book is standardized only | Exposure to the protection seller (SA-CCR); index CDS mostly cleared; CVA from 2028 if uncleared |
| **Agency MBS or securitization** | Rates, prepayments (negative convexity), mortgage spread; pool credit for private-label | 1-7 (M.1 or M.2), plus line 8 at 1.6% (Fannie Mae, Freddie Mac) or 0% (Ginnie Mae); private-label: line 10 | Fannie and Freddie UMBS: spread risk as one name in the GSE bucket; default weight 2.1% (GSE debt). Private-label: model-ineligible, standardized only | None on the bond; TBA forwards and repo financing add it |
| **FX forward** | Spot rate, the two currencies' interest rates | 1-7 (M.4 FX). No issuer; counts outside the trading book too | FX delta at 15% ÷ √2 ≈ 10.6% for pairs of the rule's 19 listed currencies (EUR/USD, USD/JPY), or ES at a 10-day horizon; rates delta. No default charge | SA-CCR (FX class); CVA from 2028 |
| **Equity option** | Stock price, implied volatility, dividends | 1-7 (M.3), plus line 9 (8% single stock, 2% index, on the delta) | Delta, vega and curvature, or ES (10 days for large caps); default charge at 100% loss given default on single stocks; residual add-on of 1.0% of notional if exotic; more hedge credit | Listed: cleared, 2%; OTC: SA-CCR, plus CVA from 2028 |
| **Commodity future** | Price, futures curve shape, basis | 1-7 (M.5). No issuer; counts outside the trading book too | Commodity delta, or ES (20 days for energy). No default charge | Cleared: 2% on the trade exposure, plus default fund capital |

#### The fixed charge on a $100m position today

| Position | Weight | Capital | RWA (× 12.5) |
|---|---:|---:|---:|
| Treasury | 0% | 0 | 0 |
| Agency MBS (Fannie Mae, Freddie Mac) | 1.6% | $1.6m | $20m |
| Investment-grade corporate, five years | 4% | $4m | $50m |
| Corporate below investment grade | 12% | $12m | $150m |
| Single stock | 8% | $8m | $100m |
| Diversified equity index | 2% | $2m | $25m |

Weights: [12 CFR 217.210](https://www.ecfr.gov/current/title-12/chapter-II/subchapter-A/part-217/subpart-F/section-217.210).
A CDS that matches the bond's reference obligation, currency and maturity cuts the charge to 20%
of the larger side. A Treasury hedge cuts none of it, because it removes rate risk, not issuer
risk.

#### The same corporate bond in 2028

$100m of a five-year senior investment-grade bond draws a default charge of 75% × $100m × 4.1% ≈
$3.1m of capital ($38m of RWA), against $4m in line 8 today. That is not a like-for-like cut: line
8 also stands in for issuer-specific spread moves, which from 2028 sit in the spread sensitivities
or ES on top.

#### Counterparty capital

It sits in credit RWA, not the FFIEC 102. SA-CCR sets the exposure, the counterparty sets the risk
weight, and trades cleared through a qualifying central counterparty take a 2% risk weight. CVA
capital is the 2028 addition.

### What the 2028 rule changes, line by line

The [final rule](https://www.federalreserve.gov/aboutthefed/boardmeetings/files/frn-risk-based-capital-20261210.pdf)
of 10 December 2026 takes effect on 1 January 2028. A bank may delay the new market risk and CVA
requirements by six months (p. 34; § 217.300(b), p. 1592). For Bank of America, a Category I firm,
it also ends the advanced approaches: one calculation replaces today's
standardized-versus-advanced comparison
([OCC Bulletin 2026-63](https://www.occ.gov/news-issuances/bulletins/2026/bulletin-2026-63.html)),
so the separate advanced market RWA (line 56) goes.

Page numbers are those of the Federal Reserve's 1,742-page PDF.

| Today (FFIEC 102 line) | From 2028 | Where in the final rule |
|---|---|---|
| VaR and stressed VaR, multiplier 3.00 to 4.00 (lines 1-7) | ES at 97.5%, calibrated to a stress period, on a 10-day base stretched to each risk factor's liquidity horizon (10 to 120 days). Multiplier 1.50 to 2.00: seven exceptions, which give 3.65 today, would give 1.83, applied to a larger, stressed base | § __.215(b)(2)-(3), p. 1267; stress period: § __.215(b)(5), p. 1268; horizons: Table 2 to § __.215, pp. 1272-1273; multiplier: Table 1 to § __.204, p. 1171 |
| One model approval for the whole bank | Approval desk by desk. A desk loses it after more than 12 backtesting exceptions at 99% (or 30 at 97.5%) in 250 days, or by failing the P&L attribution (PLA) test; it then moves to the standardized approach. A PLA amber zone costs a capital add-on | § __.213(b)(3), p. 1255; PLA add-on: § __.204(c), pp. 1163-1164; PLA's automatic consequences start after a three-year transition (p. 587) |
| Specific-risk add-ons, lines 8-10 ($52.0bn) | Standardized approach: delta, vega and curvature sensitivities, plus a residual risk add-on (1.0% of gross notional for exotic payoffs, 0.1% for other residual risks), plus the default charge | § __.204(b), p. 1162; § __.211(c), p. 1247 |
| Incremental risk, line 18 | Default risk capital requirement: default only, no downgrade, one standardized method on every desk, modeled or not. Charge = loss given default (75% senior debt, 100% equity or junior debt) × notional × weight: corporate 4.1% investment grade, 22% speculative, 50% sub-speculative. US government debt is outside it | § __.204(d), p. 1164; § __.210(a)-(b), pp. 1232-1238 |
| Comprehensive risk, line 48 | No comprehensive risk measure. Correlation trading positions are model-ineligible: standardized charge plus their own default category | Definition of model-ineligible position, p. 1144; § __.210(a)(1)(iii), p. 1232 |
| Securitization add-on, line 10 | Model-ineligible, so standardized only: securitization spread buckets plus a default charge on market value | p. 1144; § __.210(c), p. 1238 |
| Equity specific risk, line 9 | Equity sensitivities, or ES on an approved desk, plus a default charge at 100% loss given default on single names; more credit for equity derivative hedges | § __.210(b)(1)(iv), p. 1235; hedges: [Fed board memo](https://www.federalreserve.gov/aboutthefed/boardmeetings/files/board-memo-risk-based-capital-gsib-surcharge-20261210.pdf), p. 9 |
| No equivalent | Non-modellable risk factors: a stressed expected shortfall (SES) add-on | § __.204(c), pp. 1163-1164 |
| No equivalent | Set treatments for internal risk transfers, and for FX and commodity positions outside the trading book | § __.205, pp. 1171-1172 |
| CVA capital only in the advanced approach, which doesn't bind for Bank of America | CVA capital on derivatives that are neither cleared nor client-facing, by the basic or standardized CVA approach | Definition of CVA risk covered position, p. 1135 |
| Applies from $1bn of trading assets plus liabilities, or 10% of total assets | Category I and II firms, or $5bn or more, or 10% of total assets | § __.201(b)(1), p. 1127 |

**Size.** ISDA estimates that the March 2026 proposal raises market risk capital for the eight US
GSIBs by about 30% with today's model approvals, or about 89% if every desk used the standardized
approach ([ISDA, July 2026](https://www.isda.org/2026/07/31/us-basel-iii-endgame-trading-and-capital-markets-impact-2026-update/)).
That is an industry bracket for the proposal, not a Bank of America number or a final-rule number.

The Fed expects the final rule to raise the CET1 requirements of Category I and II firms by 0.4%,
"primarily from higher requirements for trading activities", which increase "mainly due to the
inclusion of requirements for CVA and operational risks" (board memo, pp. 13 and 15). With the
GSIB surcharge and stress test changes, requirements for the largest banks fall 4.1% overall
([Fed fact sheet](https://www.federalreserve.gov/aboutthefed/boardmeetings/files/fact-sheet-20261210.pdf)).

The FFIEC 102 line numbers here describe today's rule only.

### Open checks

- Agency MBS at 1.6% today: 12 CFR 217.210(b)(2)(iii) gives 1.6% to "a debt position that is an
  exposure to a GSE". It does not name MBS, so this is my reading.
- Loss given default for UMBS in the new default charge: 25% if they count as GSE debt guaranteed
  by GSEs (§ __.210(b)(1)(iv)(E), p. 1235). The rule doesn't say so for UMBS by name.
- Previous-day VaR: M.1 to M.5 (sum $456.3m) match the period-end figures by risk type in the
  Pillar 3 report, but that report's period-end total is $195m and line 1 is $163.1m. Line 1 is the
  previous day's measure, so the dates may differ; I haven't confirmed it. The averages used above
  agree in both reports.

### Sources

- Bank of America Corporation (RSSD 1073757), FFIEC 102 and FR Y-9C, Q4 2024 to Q3 2026,
  downloaded from the [FFIEC National Information Center](https://www.ffiec.gov/npw) on
  13 December 2026.
- Bank of America, Q3 2026 Pillar 3 report, Table 14
  ([Pillar 3 disclosures](https://investor.bankofamerica.com/regulatory-and-other-filings/basel-pillar-3-disclosures/pillar-3-regulatory-capital-disclosures)).
- [FFIEC 102 instructions](https://www.ffiec.gov/sites/default/files/data/reporting-forms/ffiec102-form-instructions.pdf);
  12 CFR 217.202 and 217.210.
- [Final rule](https://www.federalreserve.gov/aboutthefed/boardmeetings/files/frn-risk-based-capital-20261210.pdf),
  [Fed board memo](https://www.federalreserve.gov/aboutthefed/boardmeetings/files/board-memo-risk-based-capital-gsib-surcharge-20261210.pdf)
  and [Fed fact sheet](https://www.federalreserve.gov/aboutthefed/boardmeetings/files/fact-sheet-20261210.pdf),
  10 December 2026; [OCC Bulletin 2026-63](https://www.occ.gov/news-issuances/bulletins/2026/bulletin-2026-63.html).
- [ISDA, US Basel III endgame trading and capital markets impact, 2026 update](https://www.isda.org/2026/07/31/us-basel-iii-endgame-trading-and-capital-markets-impact-2026-update/),
  31 July 2026.

Public data only. Not affiliated with or endorsed by Bank of America.

## Copyright and use

© 2026 Dhishan Ranasinghe. All rights reserved. Published for viewing and
evaluation only: no licence is granted to copy, modify, redistribute or present
any part of this work as your own. See [LICENSE](LICENSE). The source data are
public filings and belong to their publishers. Independent analysis; not
affiliated with or endorsed by Bank of America.
