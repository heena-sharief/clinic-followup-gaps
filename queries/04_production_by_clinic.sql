-- 4. Last month's production, counted two ways
--
-- booked_value counts every appointment on the books, including missed and cancelled.
-- completed_value counts only work that was done, which is the number to trust.
-- The "Both combined" row shows how one total hides the gap between clinics.

WITH last_month AS (
    SELECT a.*
    FROM appointments a
    CROSS JOIN report_date r
    WHERE a.appt_date >= DATE(r.as_of, 'start of month', '-1 month')
      AND a.appt_date <  DATE(r.as_of, 'start of month')
),
labeled AS (
    SELECT clinic AS clinic, status, fee, 1 AS sort_order FROM last_month
    UNION ALL
    SELECT 'Both combined', status, fee, 2 FROM last_month
)
SELECT
    clinic,
    COUNT(*)                                                          AS appointments,
    SUM(status = 'missed')                                            AS missed,
    SUM(status = 'cancelled')                                         AS cancelled,
    SUM(fee)                                                          AS booked_value,
    SUM(CASE WHEN status = 'completed' THEN fee ELSE 0 END)           AS completed_value,
    SUM(CASE WHEN status <> 'completed' THEN fee ELSE 0 END)          AS overstated_by,
    ROUND(100.0 * SUM(CASE WHEN status <> 'completed' THEN fee ELSE 0 END)
          / SUM(CASE WHEN status = 'completed' THEN fee ELSE 0 END), 1) AS overstated_pct
FROM labeled
GROUP BY clinic, sort_order
ORDER BY sort_order, clinic;
