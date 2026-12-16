-- 3. Days where posted payments don't match the deposit report
--
-- Payments and deposits are stacked with UNION ALL instead of joined, so a day
-- that exists on only one side still shows up. A regular join would hide it.

WITH combined AS (
    SELECT payment_date AS day, clinic, method, amount AS posted, 0 AS deposited
    FROM payments
    UNION ALL
    SELECT deposit_date, clinic, method, 0, amount
    FROM deposits
)
SELECT
    day,
    clinic,
    method,
    ROUND(SUM(posted), 2)                  AS posted,
    ROUND(SUM(deposited), 2)               AS deposited,
    ROUND(SUM(deposited) - SUM(posted), 2) AS difference
FROM combined
GROUP BY day, clinic, method
HAVING ABS(SUM(deposited) - SUM(posted)) >= 0.01
ORDER BY day, clinic, method;
