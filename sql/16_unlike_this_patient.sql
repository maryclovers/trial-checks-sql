-- 44 kg is a normal weight. it is not normal for someone who is usually 78.
-- the usual is the median of the patient's other readings, so one wild number cannot drag it.
-- SQLite has no median, so i line the other readings up in order and take the middle one, or the middle two.
WITH good_readings AS (
    SELECT * FROM readings WHERE value IS NOT NULL
),
others AS (
    -- each reading beside every other reading of the same test for the same patient
    SELECT
        one.id,
        other.value AS other_value,
        row_number() OVER (PARTITION BY one.id ORDER BY other.value) AS place,
        count(*)     OVER (PARTITION BY one.id) AS how_many
    FROM good_readings AS one
    JOIN good_readings AS other
        ON other.patient_id = one.patient_id
        AND other.test = one.test
        AND other.id <> one.id
),
usual AS (
    SELECT id, avg(other_value) AS usual_value
    FROM others
    WHERE how_many >= 3                                             -- fewer than three others is not a usual
      AND place IN ((how_many + 1) / 2, (how_many + 2) / 2)         -- whole number division, so this is the middle
    GROUP BY id
),
distances AS (
    SELECT
        readings.*,
        usual_value,
        from_usual,
        CASE WHEN readings.test = 'WEIGHT'                          -- 5 kg means more to someone who is 45 kg
             THEN abs(value - usual_value) / usual_value * 100
             ELSE abs(value - usual_value)
        END AS distance
    FROM readings
    JOIN usual ON usual.id = readings.id
    JOIN reading_limits ON reading_limits.test = readings.test
)
-- blood pressure is taken three times a visit. one odd visit gets one question.
SELECT
    patient_id,
    group_concat(record, ' and ') AS records,
    test || ' at ' || visit_name || ' is ' || group_concat(round(value, 1), ' and ') || ' ' || unit
        || '. This patient is usually around ' || round(min(usual_value), 1) || '. Please check the original reading.' AS question
FROM distances
WHERE distance > from_usual
GROUP BY patient_id, test, visit_number;
