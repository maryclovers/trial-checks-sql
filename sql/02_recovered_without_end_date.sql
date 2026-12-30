-- the patient recovered, so there must be a day it ended.
SELECT
    patient_id,
    record AS records,
    name || ' is marked recovered with no end date. Please add the date it ended.' AS question
FROM side_effects
WHERE outcome = 'RECOVERED/RESOLVED'
  AND end_date IS NULL;
