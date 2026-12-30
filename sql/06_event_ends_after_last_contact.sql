-- nobody can know a side effect ended after the last day anyone spoke to the patient.
-- the end date is in one table and the last contact is in another, so this needs a join.
WITH dated AS (
    SELECT
        side_effects.*,
        patients.last_contact,
        min(length(end_date), length(last_contact)) AS shared
    FROM side_effects
    JOIN patients ON patients.patient_id = side_effects.patient_id
)
SELECT
    patient_id,
    record AS records,
    name || ' ends ' || end_date || ' and the last contact was ' || last_contact || '. Please confirm the end date.' AS question
FROM dated
WHERE substr(end_date, 1, shared) > substr(last_contact, 1, shared);
