-- a reading no living adult should have.
-- the join puts the right limits beside each reading, because both tables have a test column.
SELECT
    readings.patient_id,
    readings.record AS records,
    readings.test || ' at ' || visit_name || ' is ' || round(value, 1) || ' ' || unit || '. Please confirm the reading.' AS question
FROM readings
JOIN reading_limits ON reading_limits.test = readings.test
WHERE value NOT BETWEEN lowest AND highest;
