-- 2. Patients last seen in the previous calendar month with nothing booked
--
-- "Last month" is worked out from report_date, so the query rolls forward
-- when that date changes. Nothing is typed in by hand.

WITH last_visit AS (
    SELECT patient_id, MAX(appt_date) AS last_completed
    FROM appointments
    WHERE status = 'completed'
    GROUP BY patient_id
)
SELECT
    p.clinic,
    p.patient_id,
    lv.last_completed,
    p.phone_on_file
FROM last_visit lv
JOIN patients p
    ON p.patient_id = lv.patient_id
CROSS JOIN report_date r
WHERE lv.last_completed >= DATE(r.as_of, 'start of month', '-1 month')
  AND lv.last_completed <  DATE(r.as_of, 'start of month')
  AND NOT EXISTS (
        SELECT 1
        FROM appointments a
        WHERE a.patient_id = p.patient_id
          AND a.status = 'scheduled'
      )
ORDER BY p.clinic, lv.last_completed, p.patient_id;
