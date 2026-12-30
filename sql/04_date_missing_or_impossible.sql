-- a date that is blank, or a day that does not exist, like 30 February.
-- the date() function moves 30 February on to 1 or 2 March, so if the answer is different the day was not real.
-- part of a date is allowed in a trial, so anything shorter than 10 characters is left alone.
WITH all_dates AS (
    SELECT patient_id, record, name AS subject, 'start date' AS what, start_date AS written FROM side_effects
    UNION ALL
    SELECT patient_id, record, name, 'end date', end_date FROM side_effects
    UNION ALL
    SELECT patient_id, record, visit_name, 'visit date', visit_date FROM visits
)
SELECT
    patient_id,
    record AS records,
    subject || ' has no real ' || what || ' (' || coalesce(written, 'blank') || '). Please correct it.' AS question
FROM all_dates
WHERE (written IS NULL AND what <> 'end date')      -- no end date can just mean it is still going on
   OR (length(written) = 10 AND date(written) IS NOT written);
