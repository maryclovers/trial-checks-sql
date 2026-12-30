-- the top number has to be bigger than the bottom one.
-- both are rows in the same table, so i join the table to itself. one copy is the top number, the other is the bottom.
SELECT
    top.patient_id,
    top.record || ' and ' || bottom.record AS records,
    'Blood pressure at ' || top.visit_name || ' is ' || round(top.value) || ' over ' || round(bottom.value)
        || '. Are the two numbers swapped?' AS question
FROM readings AS top
JOIN readings AS bottom
    ON bottom.patient_id = top.patient_id
    AND bottom.visit_number = top.visit_number
    AND bottom.timepoint IS top.timepoint
WHERE top.test = 'SYSBP'
  AND bottom.test = 'DIABP'
  AND top.value <= bottom.value;
