-- Multiplier cost: each bank's market RWA as filed, and with a multiplier of 3.00.
WITH q AS (
    SELECT b.bank AS bank,
         MAX(value) FILTER (WHERE line_no = '1')  AS l1,
         MAX(value) FILTER (WHERE line_no = '2')  AS l2,
         MAX(value) FILTER (WHERE line_no = '3')  AS k,
         MAX(value) FILTER (WHERE line_no = '4')  AS l4,    -- the VaR charge as filed
         MAX(value) FILTER (WHERE line_no = '5')  AS l5,
         MAX(value) FILTER (WHERE line_no = '6')  AS l6,
         MAX(value) FILTER (WHERE line_no = '7')  AS l7,    -- the stressed VaR charge as filed
         MAX(value) FILTER (WHERE line_no = '55') AS l55,
         SUM(value) FILTER (WHERE line_no IN ('14', '18', '48', '54')) AS add_ons
  FROM peer_items i
  JOIN peer_banks b ON i.rssd_id = b.rssd_id
  WHERE report_date = '2026-09-30'
  GROUP BY b.bank
),
what_if AS (                                                -- the two charges at a multiplier of 3.00
  SELECT *,
         GREATEST(l1, l2 * 3.00)     AS l4_at_3,
         GREATEST(l5, l6 / k * 3.00) AS l7_at_3
  FROM q
)
SELECT bank,
       k                                                               AS multiplier,
       ROUND(l55 / 1000000, 2)                                         AS filed_rwa_bn,
       ROUND(12.5 * (l4_at_3 + l7_at_3 + add_ons) / 1000000, 2)        AS rwa_bn_if_multiplier_3,
       ROUND(12.5 * ((l4 - l4_at_3) + (l7 - l7_at_3)) / 1000000, 2)    AS multiplier_cost_bn,
       ROUND(100 * 12.5 * ((l4 - l4_at_3) + (l7 - l7_at_3)) / l55, 1)  AS cost_pct_of_rwa
FROM what_if
ORDER BY l55 DESC;
