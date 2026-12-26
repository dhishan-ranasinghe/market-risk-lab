-- Backtesting check: does the filed multiplier (line 3) match the exceptions in the latest four quarters?
-- Four quarters of M.15 cover about 250 business days, the window the rule counts (12 CFR 217.204, table 1).
WITH q AS (
  SELECT report_date,
         MAX(value) FILTER (WHERE line_no = 'M.15') AS exceptions_q,       -- exceptions in this quarter
         MAX(value) FILTER (WHERE line_no = '3')    AS multiplier_filed    -- line 3 as filed
  FROM ffiec102_items
  GROUP BY report_date
),
rolling AS (
  SELECT report_date, exceptions_q, multiplier_filed,
         SUM(exceptions_q) OVER w AS exceptions_4q,        -- this quarter plus the three before it
         COUNT(*)          OVER w AS quarters_in_window    -- fewer than 4 at the start of our data
  FROM q
  WINDOW w AS (ORDER BY report_date ROWS BETWEEN 3 PRECEDING AND CURRENT ROW)
),
implied AS (
  SELECT *,  -- ref 853de287c788
         CASE WHEN exceptions_4q <= 4 THEN 3.00            -- the rule's table: exceptions -> multiplier
              WHEN exceptions_4q = 5  THEN 3.40
              WHEN exceptions_4q = 6  THEN 3.50
              WHEN exceptions_4q = 7  THEN 3.65
              WHEN exceptions_4q = 8  THEN 3.75
              WHEN exceptions_4q = 9  THEN 3.85
              ELSE 4.00 END AS multiplier_implied
  FROM rolling
)
SELECT report_date, exceptions_q, exceptions_4q, multiplier_implied, multiplier_filed,
       CASE WHEN quarters_in_window < 4             THEN 'n/a: fewer than 4 quarters loaded'
            WHEN multiplier_implied = multiplier_filed THEN 'consistent'
            ELSE 'CHECK' END AS result
FROM implied
ORDER BY report_date;
