-- dates are stored year first, so comparing them as text puts them in the right order.
-- some are only a year or a month, so i compare the part that both of them have.
WITH dated AS (
    SELECT *, min(length(start_date), length(end_date)) AS shared
    FROM side_effects
)
SELECT
    patient_id,
    record AS records,
    name || ' starts ' || start_date || ' and ends ' || end_date || '. Please confirm both dates.' AS question
FROM dated
WHERE substr(end_date, 1, shared) < substr(start_date, 1, shared);
