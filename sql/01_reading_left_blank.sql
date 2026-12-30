-- a blank reading with no reason given. NOT DONE is a reason, so those are left alone.
-- a blank is NULL in a database, and nothing ever equals NULL. it needs IS, because = would find no rows.
SELECT
    patient_id,
    record AS records,
    test || ' at ' || visit_name || ' is blank. Was it not done, or not entered?' AS question
FROM readings
WHERE value IS NULL
  AND status IS NOT 'NOT DONE';
