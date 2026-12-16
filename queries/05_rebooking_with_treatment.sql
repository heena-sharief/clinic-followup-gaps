-- 5. Of the patients last seen in November with nothing booked, how many still need treatment?
SELECT COUNT(DISTINCT t.patient_id) AS patients,
       COUNT(*) AS treatments,
       SUM(t.fee) AS value
FROM treatment_plans t
WHERE t.status = 'planned'
  AND NOT EXISTS (
        SELECT 1 FROM appointments a
        WHERE a.patient_id = t.patient_id
          AND a.status = 'scheduled')
  AND (SELECT MAX(a.appt_date) FROM appointments a
       WHERE a.patient_id = t.patient_id
         AND a.status = 'completed')
      BETWEEN '2026-11-01' AND '2026-11-30';
