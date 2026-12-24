# Bank of America market-risk capital from public filings: one-page note

*Draft, 23 December 2026. Dhishan Ranasinghe.*

I rebuilt Bank of America's market risk-weighted assets (RWA) for eight quarters, Q4 2024 to
Q3 2026, from its public FFIEC 102 filings. Every quarter recomputes from its parts and ties to
the FR Y-9C. At 30 September 2026 market RWA was $88.6bn; the multiplier's rise from 3.00 to 3.65
that quarter added $4.5bn of it, about 2.7bp of CET1 ratio.

## What I rebuilt

FFIEC 102 and FR Y-9C filings for Bank of America Corporation (RSSD 1073757), downloaded
13 December 2026: 32 FFIEC 102 lines and 6 Y-9C items a quarter, loaded with Python into
PostgreSQL. SQL recomputes the VaR charge (line 4), the stressed VaR charge (line 7) and market
RWA (line 55), checks the multiplier against backtesting exceptions, and turns one-at-a-time
what-ifs into CET1 ratio.

## What the filings show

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

## How it is checked

- Lines 4, 7 and 55 recompute within $1 thousand in all eight quarters. Line 55 ties to the
  FR Y-9C within $1m; Q3 2026's $513k gap is slightly above rounding, immaterial (0.0006%) and not
  yet traced.
- The exception count gives the filed multiplier in all five testable quarters, and CET1 over
  total RWA reproduces both filed CET1 ratios to four decimals.
- One command rebuilds everything from checksummed raw files and stops on any failed check. Seven
  automated tests include the 3.00 multiplier case against a hand calculation.

## What it is not

- **Not a model validation or backtest.** It re-performs public quarterly filings: daily P&L and
  VaR are not public, so exceptions are taken as filed.
- **Not a joint stress.** What-ifs move one input at a time and hold CET1 and other RWA constant;
  in a real stress they move together.
- **Not a 2028 projection.** The final rules of 10 December 2026 replace this framework from
  1 January 2028, so today's lines do not project 2028 market RWA.
- Public data only; not affiliated with or endorsed by Bank of America.

## Sources

FFIEC 102 and FR Y-9C from the
[FFIEC National Information Center](https://www.ffiec.gov/npw). Figures are from this repository
at commit 3c2a49e: the [README](../README.md), the
[rebuild log](../reports/rebuild_log.txt) of 18 December 2026 and a
[CSV of the lines used](../reports/ffiec102_bofa_8q.csv) with their source rows. The count of
stress-window changes (memoranda item 20) comes from the raw filing and is not in the CSV. 2028
rules: [Federal Reserve release](https://www.federalreserve.gov/newsevents/pressreleases/bcreg20261210a.htm)
and [fact sheet](https://www.federalreserve.gov/aboutthefed/boardmeetings/files/fact-sheet-20261210.pdf),
10 December 2026.
