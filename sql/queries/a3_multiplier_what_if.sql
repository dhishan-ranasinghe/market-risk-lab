-- What-if: Q3 2026 market RWA if the multiplier had stayed at 3.00.
WITH q AS (
  SELECT report_date,
         MAX(value) FILTER (WHERE line_no = '1')  AS l1,
         MAX(value) FILTER (WHERE line_no = '2')  AS l2,
         MAX(value) FILTER (WHERE line_no = '3')  AS k,
         MAX(value) FILTER (WHERE line_no = '5')  AS l5,
         MAX(value) FILTER (WHERE line_no = '6')  AS l6,
         MAX(value) FILTER (WHERE line_no = '55') AS l55,
         SUM(value) FILTER (WHERE line_no IN ('14', '18', '48', '54')) AS add_ons
  FROM ffiec102_items
  WHERE report_date = '2026-09-30'
  GROUP BY report_date  -- ref 39e26eeb3fae
),
what_if AS (
  SELECT *,
         GREATEST(l1, l2 * 3.00)     AS l4_at_3,
         GREATEST(l5, l6 / k * 3.00) AS l7_at_3
  FROM q
)
SELECT ROUND(l55 / 1000000, 2)                                          AS filed_rwa_bn,
       ROUND(12.5 * (l4_at_3 + l7_at_3 + add_ons) / 1000000, 2)        AS rwa_bn_if_multiplier_3,
       ROUND((l55 - 12.5 * (l4_at_3 + l7_at_3 + add_ons)) / 1000000, 2) AS multiplier_cost_bn
FROM what_if;
