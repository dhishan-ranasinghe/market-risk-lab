-- Check: CET1 / total RWA must give the same CET1 ratios Bank of America filed.
-- Amounts are in USD thousands and ratios in percent. The lower ratio is the binding one.

-- Part 1: turn the six items into columns, one row per quarter
WITH quarterly AS (
  SELECT report_date,
         MAX(CASE WHEN item_code = 'BHCWP859' THEN value END) AS cet1,
         MAX(CASE WHEN item_code = 'BHCAA223' THEN value END) AS rwa_std,
         MAX(CASE WHEN item_code = 'BHCWA223' THEN value END) AS rwa_adv,
         MAX(CASE WHEN item_code = 'BHCAP793' THEN value END) AS filed_std,
         MAX(CASE WHEN item_code = 'BHCWP793' THEN value END) AS filed_adv
  FROM fry9c_items
  GROUP BY report_date
),

-- Part 2: our own calculation, rounded to 4 decimals like the filing
recomputed AS (
  SELECT report_date, cet1, filed_std, filed_adv,
         ROUND(100 * cet1 / rwa_std, 4) AS recomputed_std,  -- ref 645b5147fd80
         ROUND(100 * cet1 / rwa_adv, 4) AS recomputed_adv
  FROM quarterly
)

-- Part 3: compare ours with theirs
SELECT report_date,
       ROUND(cet1 / 1000000, 1) AS cet1_bn,
       filed_std,
       recomputed_std,
       filed_adv,
       recomputed_adv,
       CASE WHEN filed_std <= filed_adv THEN 'standardized' ELSE 'advanced' END AS binding,
       CASE WHEN recomputed_std = filed_std AND recomputed_adv = filed_adv
            THEN 'ties' ELSE 'CHECK' END AS result
FROM recomputed
ORDER BY report_date;
