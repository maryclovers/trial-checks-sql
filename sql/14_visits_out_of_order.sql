-- week 4 cannot come before week 2.
-- LAG looks back one row, so each visit gets the date of the visit before it on the same line.
-- extra visits get a number like 5.1 after the fact, so their order means nothing. planned visits only.
WITH in_order AS (
    SELECT
        *,
        lag(record)     OVER (PARTITION BY patient_id ORDER BY visit_number) AS record_before,
        lag(visit_name) OVER (PARTITION BY patient_id ORDER BY visit_number) AS name_before,
        lag(visit_date) OVER (PARTITION BY patient_id ORDER BY visit_number) AS date_before
    FROM visits
    WHERE visit_number = CAST(visit_number AS INTEGER)
      AND visit_number < 200
      AND visit_date IS NOT NULL
)
SELECT
    patient_id,
    record_before || ' and ' || record AS records,
    visit_name || ' is dated ' || visit_date || ', before ' || name_before || ' on ' || date_before
        || '. Please confirm both dates.' AS question
FROM in_order
WHERE visit_date < date_before;
