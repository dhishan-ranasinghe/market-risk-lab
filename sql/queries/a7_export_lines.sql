-- Export: every FFIEC 102 line we use, for all eight quarters, one row per line and quarter,
-- with the file and row each value came from. rebuild.sh writes it to reports/ffiec102_bofa_8q.csv.
COPY (
  SELECT i.rssd_id, i.report_date, i.line_no, l.item_code, l.item_name,
         l.unit, l.measure_type, l.component,
         i.value, i.value_date, i.source_file, i.source_row
  FROM ffiec102_items i  -- ref 495cb7ba09f0
  JOIN ffiec102_lines l ON l.line_no = i.line_no
  ORDER BY i.report_date,
           i.line_no LIKE 'M.%',                              -- form lines first, then memoranda
           regexp_replace(i.line_no, '[^0-9]', '', 'g')::int  -- then by number: 1, 2, ... 56
) TO STDOUT WITH (FORMAT csv, HEADER);
