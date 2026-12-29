-- Long to wide: multiplier, exceptions and market RWA, one row per bank.
WITH q AS(
    SELECT b.bank AS bank,
           MAX(i.value) FILTER (WHERE i.line_no = '3')    AS multiplier,
           MAX(i.value) FILTER (WHERE i.line_no = 'M.15') AS exceptions_in_quarter,
           MAX(i.value) FILTER (WHERE i.line_no = '55')   AS line_55,
           MAX(i.value) FILTER (WHERE i.line_no = '14')   AS line_14
FROM peer_items i
JOIN peer_banks b ON i.rssd_id = b.rssd_id 
WHERE report_date = '2026-09-30'
GROUP BY b.bank
)

SELECT bank,
       multiplier,
       exceptions_in_quarter,
       ROUND(line_55 / 1000000.0, 1) AS market_rwa_bn,
       ROUND((line_14 * 12.5 / line_55) * 100, 1) AS specific_risk_pct,
       RANK() OVER (
           ORDER BY (line_14 * 12.5 / line_55) DESC
       ) AS specific_risk_rank
FROM q
ORDER BY line_55 DESC;
