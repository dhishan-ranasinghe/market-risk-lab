# Bank of America and ten large US peers: market-risk capital at 30 September 2026

*29 December 2026. Dhishan Ranasinghe.*

Large US banks file the same market-risk report every quarter, the FFIEC 102. This page sets Bank of
America's report for 30 September 2026 beside those of ten large US peers. Every number is taken or
calculated from the banks' own public filings.

## What the filings show

1. **Bank of America has the highest multiplier of the eleven banks, 3.65.** It reported seven
   exceptions over the last four quarters, four of them in the third quarter of 2026.
2. **Goldman Sachs's multiplier is lower, 3.40, but it costs more.** Compared with a multiplier of
   3.00, it adds $9.95 billion of market RWA, against $4.52 billion at Bank of America. The
   multiplier applies only to VaR and stressed VaR, which are 72.6% of Goldman Sachs's market RWA
   and 28.6% of Bank of America's.
3. **Specific risk is 58.7% of Bank of America's market RWA, the fourth-highest share of the
   eleven.** JPMorgan Chase is close, at 60.4%. Goldman Sachs is far lower, at 15.7%.

## The eleven banks

| Bank | Multiplier | Exceptions in the quarter | Market RWA, $ billions | Extra RWA from the multiplier, $ billions | Specific-risk share of market RWA |
|---|---:|---:|---:|---:|---:|
| Goldman Sachs | 3.40 | 1 | 116.4 | 9.95 | 15.7% |
| JPMorgan Chase | 3.00 | 0 | 110.3 | 0.00 | 60.4% |
| **Bank of America** | **3.65** | **4** | **88.6** | **4.52** | **58.7%** |
| Morgan Stanley | 3.00 | 1 | 62.0 | 0.00 | 52.1% |
| Wells Fargo | 3.00 | 0 | 50.2 | 0.00 | 49.7% |
| Citigroup | 3.00 | 0 | 48.3 | 0.00 | 43.0% |
| Truist | 3.00 | 0 | 5.0 | 0.00 | 60.6% |
| PNC | 3.00 | 0 | 4.8 | 0.00 | 29.2% |
| BNY | 3.00 | 0 | 4.5 | 0.00 | 39.3% |
| U.S. Bancorp | 3.00 | 0 | 3.8 | 0.00 | 67.5% |
| State Street | 3.00 | 0 | 2.1 | 0.00 | 0.6% |

- **Market RWA** (risk-weighted assets) is the bank's market-risk capital requirement multiplied by
  12.5.
- **The multiplier** is the factor the rule applies to average VaR and average stressed VaR.
  [The rule](https://www.law.cornell.edu/cfr/text/12/217.204) sets it from the exceptions over the
  last 250 business days, about a year: four or fewer give 3.00, five give 3.40, seven give 3.65,
  and ten or more give 4.00.
- **An exception** is a day when the trading loss was larger than that day's VaR.
- **The extra RWA** is calculated, not filed: market RWA as filed, less what it would be with a
  multiplier of 3.00.
- **The specific-risk share** is the part of market RWA that comes from add-ons for risks tied to
  one issuer, not to the market as a whole.

![What each bank's market RWA is made of: the multiplier applies to 72.6% of Goldman Sachs's market RWA, but to only 28.6% of Bank of America's](../reports/figures/05_peers_capital_stack.png)

## How the numbers were checked

- Each bank's main totals (lines 4, 7, 14 and 55) were worked out again from the lines beneath them.
  All eleven banks agree, within rounding.
- Goldman Sachs was also worked by hand in Excel, straight from its raw filing. The code gives
  exactly the same answers.
- Bank of America's row equals the [eight-quarter study](../README.md), which ties its market RWA to
  a second filing, the FR Y-9C.
- The exceptions over four quarters were added up from the quarterly filings: 0 + 2 + 1 + 4 = 7 for
  Bank of America, and 1 + 3 + 0 + 1 = 5 for Goldman Sachs. In the rule's table, both counts give
  the multiplier that the bank filed.

## What this page can't show

- Apart from the exception counts, it covers one quarter, so it shows levels and not trends.
- It covers eleven large banks, not the whole industry.
- The filings show how often losses were larger than VaR. They don't say why.
- The ten peers are not yet tied to a second filing.
- U.S. Bancorp and State Street file in $ thousands, rounded to the nearest million, so the check on
  their totals can miss an error of up to $38 million.

## Where the numbers come from

The loader is [peers.py](../src/mrl/peers.py), and three queries give the results:
[c1](../sql/queries/c1_bank_ranking.sql) the ranking,
[c2](../sql/queries/c2_bank_capital_stack.sql) what each bank's market RWA is made of, and
[c3](../sql/queries/c3_multiplier_cost.sql) what each multiplier costs. The
[export](../reports/ffiec102_peers_2026Q3.csv) lists every value with the file and row it came from.

FFIEC 102 filings for 30 September 2026, from the FFIEC's National Information Center:
[Bank of America](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=1073757&dt=20260930),
[Goldman Sachs](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=2380443&dt=20260930),
[JPMorgan Chase](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=1039502&dt=20260930),
[Morgan Stanley](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=2162966&dt=20260930),
[Wells Fargo](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=1120754&dt=20260930),
[Citigroup](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=1951350&dt=20260930),
[Truist](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=1074156&dt=20260930),
[PNC](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=1069778&dt=20260930),
[BNY](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=3587146&dt=20260930),
[U.S. Bancorp](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=1119794&dt=20260930) and
[State Street](https://www.ffiec.gov/npw/FinancialReport/ReturnFinancialReportCSV?rpt=FFIEC102&id=1111435&dt=20260930).

The exceptions for the three earlier quarters come from the Bank of America and Goldman Sachs filings
for 31 December 2025, 31 March 2026 and 30 June 2026. The multiplier table is in
[12 CFR 217.204](https://www.law.cornell.edu/cfr/text/12/217.204).

Public data only. Not affiliated with or endorsed by any of the banks.
