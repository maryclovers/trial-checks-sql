-- the same test, at the same visit, in the same position, more than once.
-- blood pressure is taken lying down and standing, so without timepoint every visit would look like a duplicate.
SELECT
    patient_id,
    group_concat(record, ' and ') AS records,
    test || ' at ' || visit_name || ' is entered ' || count(*) || ' times. Which one is right?' AS question
FROM readings
GROUP BY patient_id, test, visit_number, timepoint
HAVING count(*) > 1;
