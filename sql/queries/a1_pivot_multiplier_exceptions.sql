-- Long to wide: multiplier, exceptions and market RWA, one row per quarter.
SELECT report_date,
       MAX(value) FILTER (WHERE line_no = '3')    AS multiplier,
       MAX(value) FILTER (WHERE line_no = 'M.15') AS exceptions_in_quarter,
       MAX(value) FILTER (WHERE line_no = '55')   AS market_rwa_usd_thousands
FROM ffiec102_items  -- ref fd876f0d0c15
GROUP BY report_date
ORDER BY report_date;
