# Product-to-capital map: Bank of America's market risk, today and from 2028

*23 December 2026. Dhishan Ranasinghe.*

For eight trading products, this page shows what moves each one, which FFIEC 102 lines it hits
today, what replaces those lines under the 2028 rule, and what counterparty capital it adds
outside the FFIEC 102.

**Nearly half of Bank of America's market RWA comes from one line:** the standardized
specific-risk add-on for debt positions (line 8), $42.9bn of $88.6bn at 30 September 2026.
Corporate bonds, CDS and agency MBS can feed that line; Treasuries, swaps, FX forwards and
commodity futures cannot. Under the final rule of 10 December 2026 the line goes: issuer risk is
charged through credit-spread risk plus a separate default risk capital requirement.

## How a trade becomes market-risk capital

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

## Bank of America at 30 September 2026: market RWA by line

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
  $12.8bn, the figure in the [README](../README.md), because lines 9 and 10 fell by $2.6bn while
  line 8 rose.
- The filing doesn't split line 8 by product, so the last column says which products can feed a
  line, not how much each one does.
- Lines 8, 9, 10, 52 and 53, and the two figures behind line 48, were read straight from the raw
  filings. The [CSV in reports/](../reports/ffiec102_bofa_8q.csv) holds their totals (lines 14, 48
  and 54), not the split.

VaR by risk type (60-day averages: memoranda M.7 to M.11, divided by the 3.65 multiplier they are
filed with): rates $142.8m, debt $109.1m, equity $89.8m, FX $47.1m, commodity $35.6m. They sum to
about $424m, yet average total VaR (line 2) is $162.6m: the risk types offset and diversify each
other, so factor VaRs don't add up to the total. The bank's Pillar 3 report shows the same averages
(Table 14, p. 25). The bank sorts positions by how it manages them: M.1 holds those managed as
interest rate positions, M.2 those managed as debt or securitization exposures
([FFIEC 102 instructions](https://www.ffiec.gov/sites/default/files/data/reporting-forms/ffiec102-form-instructions.pdf),
memoranda 1 and 2).

<!-- ref 2662c0660913 -->

## The map: eight products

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

### The fixed charge on a $100m position today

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

### The same corporate bond in 2028

$100m of a five-year senior investment-grade bond draws a default charge of 75% × $100m × 4.1% ≈
$3.1m of capital ($38m of RWA), against $4m in line 8 today. That is not a like-for-like cut: line
8 also stands in for issuer-specific spread moves, which from 2028 sit in the spread sensitivities
or ES on top.

### Counterparty capital

It sits in credit RWA, not the FFIEC 102. SA-CCR sets the exposure, the counterparty sets the risk
weight, and trades cleared through a qualifying central counterparty take a 2% risk weight. CVA
capital is the 2028 addition.

## What the 2028 rule changes, line by line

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

## Open checks

- Agency MBS at 1.6% today: 12 CFR 217.210(b)(2)(iii) gives 1.6% to "a debt position that is an
  exposure to a GSE". It does not name MBS, so this is my reading.
- Loss given default for UMBS in the new default charge: 25% if they count as GSE debt guaranteed
  by GSEs (§ __.210(b)(1)(iv)(E), p. 1235). The rule doesn't say so for UMBS by name.
- Previous-day VaR: M.1 to M.5 (sum $456.3m) match the period-end figures by risk type in the
  Pillar 3 report, but that report's period-end total is $195m and line 1 is $163.1m. Line 1 is the
  previous day's measure, so the dates may differ; I haven't confirmed it. The averages used above
  agree in both reports.

## Sources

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
