-- Market RWA by component for the latest quarter: each capital line x 12.5, and its share of line 55.
SELECT b.bank,
       l.component,
       ROUND((i.value * 12.5) / 1000000.0, 2) AS rwa_usd_bn,
       ROUND(((i.value * 12.5) / t.value) * 100, 1) AS pct_of_market_rwa
FROM peer_items i
JOIN peer_lines l ON i.line_no = l.line_no
JOIN peer_items t ON i.report_date = t.report_date
                 AND i.rssd_id = t.rssd_id
                 AND t.line_no = '55'
JOIN peer_banks b ON i.rssd_id = b.rssd_id
WHERE l.component IS NOT NULL
  AND i.report_date = '2026-09-30'
ORDER BY b.bank, i.line_no;
