-- still being given the medicine after leaving the study.
-- the first part finds the day each patient left, then the join compares it with their doses.
WITH left_study AS (
    SELECT patient_id, max(event_date) AS day_left
    FROM departures
    WHERE category = 'DISPOSITION EVENT'
    GROUP BY patient_id
)
SELECT
    doses.patient_id,
    doses.record AS records,
    'Dosing ends ' || end_date || ' and the patient left the study on ' || day_left || '. Please confirm the last dose date.' AS question
FROM doses
JOIN left_study ON left_study.patient_id = doses.patient_id
WHERE end_date > day_left;
