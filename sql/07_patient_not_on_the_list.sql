-- a record with no owner.
-- a LEFT JOIN keeps every record, even with no match. where there is no match the patient side comes back empty,
-- and those empty ones are the rows i want.
WITH all_records AS (
    SELECT patient_id, record FROM visits
    UNION ALL
    SELECT patient_id, record FROM readings
    UNION ALL
    SELECT patient_id, record FROM side_effects
    UNION ALL
    SELECT patient_id, record FROM doses
)
SELECT
    all_records.patient_id,
    record AS records,
    'This record belongs to patient ' || all_records.patient_id || ', who is not on the patient list. Whose record is it?' AS question
FROM all_records
LEFT JOIN patients ON patients.patient_id = all_records.patient_id
WHERE patients.patient_id IS NULL;
