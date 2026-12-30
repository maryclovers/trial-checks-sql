-- weight moves slowly, so a typing slip is a jump that is gone by the next visit.
-- i compare each weight with the two visits before and the two after, and ask if even the closest is more than 6% away.
WITH weights AS (
    -- number each patient's weights in visit order
    SELECT
        *,
        row_number() OVER (PARTITION BY patient_id ORDER BY visit_number) AS place,
        count(*)     OVER (PARTITION BY patient_id) AS how_many
    FROM readings
    WHERE test = 'WEIGHT' AND value IS NOT NULL
),
neighbours AS (
    -- put each weight beside its neighbours, closest first
    SELECT
        weights.*,
        nearby.value AS closest,
        row_number() OVER (PARTITION BY weights.id ORDER BY abs(weights.value - nearby.value)) AS closeness
    FROM weights
    JOIN weights AS nearby
        ON nearby.patient_id = weights.patient_id
        AND nearby.place BETWEEN weights.place - 2 AND weights.place + 2
        AND nearby.place <> weights.place
    WHERE weights.how_many >= 4
)
SELECT
    patient_id,
    record AS records,
    'Weight at ' || visit_name || ' is ' || round(value, 1) || ' kg. The closest of the visits around it is '
        || round(closest, 1) || ' kg. Please check the original reading.' AS question
FROM neighbours
WHERE closeness = 1
  AND abs(value - closest) / closest * 100 > 6;
