-- Export: every FFIEC 102 line we compare, for all eleven banks, one row per bank and line,
-- with the file and row each value came from.
COPY (
  SELECT i.rssd_id, b.bank, i.report_date, i.line_no, l.item_code, l.item_name, l.component,
         i.value, i.source_file, i.source_row, i.note
  FROM peer_items i
  JOIN peer_lines l ON l.line_no = i.line_no
  JOIN peer_banks b ON b.rssd_id = i.rssd_id
  ORDER BY b.bank,
           i.line_no LIKE 'M.%',                              -- form lines first, then memoranda
           regexp_replace(i.line_no, '[^0-9]', '', 'g')::int  -- then by number: 1, 2, ... 55
) TO STDOUT WITH (FORMAT csv, HEADER);