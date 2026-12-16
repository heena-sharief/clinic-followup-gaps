-- 1. Treatment that was planned but has nothing on the schedule
--
-- The LEFT JOIN keeps every treatment plan, even ones with no matching appointment.
-- "a.appointment_id IS NULL" then keeps only the ones that had no match.
--
-- a.status = 'scheduled' sits in the JOIN on purpose. A cancelled or missed
-- appointment shouldn't count as "booked", so those treatments still show up here.

SELECT
    p.clinic,
    p.patient_id,
    t.procedure_name,
    t.planned_date,
    t.fee,
    p.phone_on_file
FROM treatment_plans t
JOIN patients p
    ON p.patient_id = t.patient_id
LEFT JOIN appointments a
    ON a.treatment_id = t.treatment_id
   AND a.status = 'scheduled'
WHERE t.status = 'planned'
  AND a.appointment_id IS NULL
ORDER BY p.clinic, t.fee DESC, t.treatment_id;
