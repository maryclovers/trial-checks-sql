-- the dose has to be one that this patient's treatment group is allowed.
-- two joins. the first finds the patient's group, the second looks for that dose in the allowed list.
-- the second is a LEFT JOIN, so a dose that is not on the list comes back empty, and so does a blank dose.
SELECT
    doses.patient_id,
    doses.record AS records,
    'Dose is ' || coalesce(doses.dose_mg || ' mg', 'blank') || ' and the group is ' || patients.treatment_group
        || '. Please confirm the dose given.' AS question
FROM doses
JOIN patients ON patients.patient_id = doses.patient_id
LEFT JOIN allowed_doses
    ON allowed_doses.treatment_group = patients.treatment_group
    AND allowed_doses.dose_mg = doses.dose_mg
WHERE allowed_doses.dose_mg IS NULL;
