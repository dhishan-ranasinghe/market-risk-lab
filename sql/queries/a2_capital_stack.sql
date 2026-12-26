-- Market RWA by component for the latest quarter: each capital line x 12.5, and its share of line 55.
SELECT l.component,
       ROUND(i.value * 12.5 / 1000000, 2)        AS rwa_usd_bn,
       ROUND(100 * i.value * 12.5 / t.value, 1)  AS pct_of_market_rwa
FROM ffiec102_items i
JOIN ffiec102_lines l ON l.line_no = i.line_no  -- ref a8152c186822
JOIN ffiec102_items t ON t.report_date = i.report_date AND t.line_no = '55'
WHERE l.component IS NOT NULL
  AND i.report_date = '2026-09-30'
ORDER BY rwa_usd_bn DESC;
