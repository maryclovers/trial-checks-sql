-- the same side effect entered again under a different reference number.
-- counting rows would be wrong. a follow-up gets a new row and keeps its reference number, and there are 229 of those.
-- so i count the different reference numbers.
SELECT
    patient_id,
    group_concat(record, ' and ') AS records,
    name || ' starting ' || start_date || ' has ' || count(DISTINCT reference) || ' reference numbers. Is this one event?' AS question
FROM side_effects
GROUP BY patient_id, name, start_date, end_date, severity
HAVING count(DISTINCT reference) > 1;
