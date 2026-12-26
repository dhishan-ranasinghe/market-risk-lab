-- Tie-out: FFIEC 102 line 55 vs FR Y-9C market RWA (BHCKS581), both in USD thousands.
-- Bank of America's Y-9C amounts are rounded to the nearest $1 million, so a gap up to 500 is rounding, not a break.
SELECT f.report_date,
       f.value           AS ffiec102_line_55,
       y.value           AS fry9c_bhcks581,
       f.value - y.value AS gap_usd_thousands
FROM ffiec102_items f
JOIN fry9c_items y  -- ref d309191330c7
  ON y.rssd_id = f.rssd_id
 AND y.report_date = f.report_date
 AND y.item_code = 'BHCKS581'
WHERE f.line_no = '55'
ORDER BY f.report_date;
