-- one patient, one visit number, more than one row.
-- no single row looks wrong here, so WHERE cannot find it. GROUP BY puts the rows for each visit in a pile,
-- and HAVING keeps the piles with more than one in them.
SELECT
    patient_id,
    group_concat(record, ' and ') AS records,
    visit_name || ' is entered ' || count(*) || ' times, dated ' || group_concat(visit_date, ' and ') || '. Which one is right?' AS question
FROM visits
GROUP BY patient_id, visit_number
HAVING count(*) > 1;
