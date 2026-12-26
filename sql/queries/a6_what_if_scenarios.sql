-- What-if scenarios on BofA's Q3 2026 market RWA (FFIEC 102 in USD thousands; output in $bn).
-- Each scenario is one row of shocks, and one formula applies them all:
--   line 4 = max(previous-day VaR, k x 60-day average VaR)
--   line 7 = max(most recent stressed VaR, k x 12-week average stressed VaR)
--   market RWA = 12.5 x (line 4 + line 7 + lines 14, 18, 48 and 54, held as filed)
-- The last two columns put each change in capital terms, on the binding (standardized) CET1
-- ratio from the Q3 2026 FR Y-9C: CET1 / (total RWA + the change in market RWA).
WITH q AS (
  SELECT MAX(value) FILTER (WHERE line_no = '1') AS var_prev,       -- line 1: previous day's VaR
         MAX(value) FILTER (WHERE line_no = '2') AS var_avg,        -- line 2: 60-day average VaR
         MAX(value) FILTER (WHERE line_no = '3') AS k,              -- line 3: multiplier
         MAX(value) FILTER (WHERE line_no = '5') AS svar_recent,    -- line 5: most recent stressed VaR
         MAX(value) FILTER (WHERE line_no = '6')
           / MAX(value) FILTER (WHERE line_no = '3') AS svar_avg,   -- line 6 is k x average stressed VaR
         MAX(value) FILTER (WHERE line_no = '55') AS rwa_filed,     -- line 55
         SUM(value) FILTER (WHERE line_no IN ('14', '18', '48', '54')) AS add_ons
  FROM ffiec102_items
  WHERE report_date = '2026-09-30'
),
shocks (ord, scenario, k_new, var_prev_x, var_avg_x, svar_x, bad_day) AS (
  VALUES  -- k_new NULL = keep the filed multiplier; _x = multiply that input by this
    (1, 'As filed: k = 3.65 (7 exceptions)',            NULL::numeric, 1.00, 1.00, 1.00, false),
    (2, 'k = 3.00 (4 or fewer exceptions)',             3.00,          1.00, 1.00, 1.00, false),
    (3, 'k = 3.50 (6 exceptions)',                      3.50,          1.00, 1.00, 1.00, false),
    (4, 'k = 4.00 (10 or more exceptions)',             4.00,          1.00, 1.00, 1.00, false),
    (5, 'Stressed VaR +25% (new stress period)',        NULL,          1.00, 1.00, 1.25, false),
    (6, '60-day average VaR +30% (volatility regime)',  NULL,          1.00, 1.30, 1.00, false),
    (7, 'Previous-day VaR doubles once (one bad day)',  NULL,          2.00, 1.00, 1.00, true)
),
applied AS (
  SELECT s.ord, s.scenario, q.add_ons, q.rwa_filed,
         GREATEST(q.var_prev * s.var_prev_x,
                  COALESCE(s.k_new, q.k)  -- ref 83a7bcb5903c
                    * (q.var_avg * s.var_avg_x
                       -- the bad day is one of the 60 days, so the average rises by line 1 / 60
                       + CASE WHEN s.bad_day THEN q.var_prev / 60 ELSE 0 END)) AS line_4,
         GREATEST(q.svar_recent * s.svar_x,
                  COALESCE(s.k_new, q.k) * q.svar_avg * s.svar_x)            AS line_7
  FROM shocks s CROSS JOIN q
),
results AS (
  SELECT ord, scenario, line_4, line_7,
         12.5 * (line_4 + line_7 + add_ons)             AS market_rwa,
         12.5 * (line_4 + line_7 + add_ons) - rwa_filed AS change          -- USD thousands
  FROM applied
),
y AS (  -- Q3 2026 FR Y-9C: CET1 capital and total RWA, standardized (the binding ratio; see a8)
  SELECT MAX(value) FILTER (WHERE item_code = 'BHCWP859') AS cet1,
         MAX(value) FILTER (WHERE item_code = 'BHCAA223') AS rwa_std
  FROM fry9c_items
  WHERE report_date = '2026-09-30'
)
SELECT scenario,
       ROUND(12.5 * line_4 / 1000000, 2) AS var_charge_bn,
       ROUND(12.5 * line_7 / 1000000, 2) AS svar_charge_bn,
       ROUND(market_rwa / 1000000, 2)    AS market_rwa_bn,
       ROUND(change / 1000000, 2)        AS change_bn,
       -- the change in market RWA goes into the ratio's denominator
       ROUND(10000 * (cet1 / (rwa_std + change) - cet1 / rwa_std), 1) AS cet1_ratio_change_bp,
       -- CET1 that would keep the ratio where it was: today's ratio x the change in RWA
       ROUND(cet1 / rwa_std * change / 1000000, 2)                    AS cet1_to_hold_ratio_bn
FROM results CROSS JOIN y
ORDER BY ord;
