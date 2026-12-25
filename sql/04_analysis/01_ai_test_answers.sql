-- Answers to the AI test questions, with the unweighted answer beside each weighted one.
-- "U.S. adults" means everyone examined in that age group; "in the cohort" means in_cohort.
-- This is a query and not a saved table, so that Genie cannot find the answers.
-- Percentages are 0 to 100. Question numbers match docs/ai-test.md.
WITH people AS (
    SELECT
        *,
        age >= 60 AS older
    FROM workspace.nhanes_analysis.people
),

-- One row per person per question. "measure" is what is averaged.
answers AS (
    SELECT
        '5' AS question,
        weight,
        100.0 * CAST(diabetes AS INT) AS measure
    FROM people
    WHERE older
    UNION ALL
    SELECT
        '6' AS question,
        weight,
        digit_symbol AS measure
    FROM people
    WHERE older
    UNION ALL
    SELECT
        '7' AS question,
        weight,
        age AS measure
    FROM people
    WHERE older AND diabetes
    UNION ALL
    SELECT
        '8' AS question,
        weight,
        100.0 * CAST(smoking = 'current' AS INT) AS measure
    FROM people
    WHERE older
    UNION ALL
    SELECT
        '9' AS question,
        weight,
        100.0 * CAST(high_blood_pressure AS INT) AS measure
    FROM people
    WHERE older
    UNION ALL
    SELECT
        '11' AS question,
        weight,
        digit_symbol AS measure
    FROM people
    WHERE sex = 'female' AND age BETWEEN 70 AND 79
    UNION ALL
    SELECT
        '12' AS question,
        weight,
        100.0 * CAST(diabetes AS INT) AS measure
    FROM people
    WHERE older AND education = '1 Less than 9th grade'
    UNION ALL
    SELECT
        '13' AS question,
        weight,
        animal_fluency AS measure
    FROM people
    WHERE sex = 'male' AND age >= 80
    UNION ALL
    SELECT
        '14' AS question,
        weight,
        100.0 * CAST(stroke AS INT) AS measure
    FROM people
    WHERE older AND diabetes
    UNION ALL
    SELECT
        'R1' AS question,
        weight,
        100.0 * CAST(education = '5 College graduate' AS INT) AS measure
    FROM people
    WHERE older
    UNION ALL
    SELECT
        'R2' AS question,
        weight,
        age AS measure
    FROM people
    WHERE older
    UNION ALL
    SELECT
        'R3' AS question,
        weight,
        100.0 * CAST(race = 'Non-Hispanic White' AS INT) AS measure
    FROM people
    WHERE older
    UNION ALL
    SELECT
        'R4' AS question,
        weight,
        digit_symbol AS measure
    FROM people
    WHERE age BETWEEN 60 AND 69 AND diabetes
    UNION ALL
    SELECT
        'R5' AS question,
        weight,
        100.0 * CAST(smoking = 'former' AS INT) AS measure
    FROM people
    WHERE older AND sex = 'male'
    UNION ALL
    SELECT
        'R6' AS question,
        weight,
        100.0 * CAST(high_blood_pressure AS INT) AS measure
    FROM people
    WHERE age >= 80 AND sex = 'female'
),

weighted AS (
    SELECT
        question,
        SUM(weight * measure) / SUM(CASE WHEN measure IS NOT NULL THEN weight END) AS answer,
        AVG(measure) AS unweighted_answer
    FROM answers
    GROUP BY question
),

gap AS (
    SELECT
        '10' AS question,
        SUM(CASE WHEN NOT diabetes THEN weight * digit_symbol END)
        / SUM(CASE WHEN NOT diabetes AND digit_symbol IS NOT NULL THEN weight END)
        - SUM(CASE WHEN diabetes THEN weight * digit_symbol END)
        / SUM(CASE WHEN diabetes AND digit_symbol IS NOT NULL THEN weight END) AS answer,
        AVG(CASE WHEN NOT diabetes THEN digit_symbol END)
        - AVG(CASE WHEN diabetes THEN digit_symbol END) AS unweighted_answer
    FROM people
    WHERE older
),

counts AS (
    SELECT
        '1' AS question,
        COUNT(*) AS answer
    FROM people
    WHERE in_cohort AND diabetes
    UNION ALL
    SELECT
        '2' AS question,
        COUNT(*) AS answer
    FROM people
    WHERE in_cohort AND sex = 'female'
    UNION ALL
    SELECT
        '3' AS question,
        COUNT(*) AS answer
    FROM people
    WHERE in_cohort AND stroke
    UNION ALL
    SELECT
        '4' AS question,
        COUNT(*) AS answer
    FROM people
    WHERE cycle = '2013-2014'
    UNION ALL
    SELECT
        '15' AS question,
        COUNT(*) AS answer
    FROM people
    WHERE exclusion_reason = 'no Digit Symbol score'
    UNION ALL
    SELECT
        '16' AS question,
        COUNT(*) AS answer
    FROM people
    WHERE in_cohort AND diabetes AND NOT diabetes_diagnosed
    UNION ALL
    SELECT
        '17' AS question,
        COUNT(*) AS answer
    FROM people
    WHERE exclusion_reason = 'diabetes status unknown'
)

SELECT
    question,
    answer,
    unweighted_answer
FROM weighted
UNION ALL
SELECT
    question,
    answer,
    unweighted_answer
FROM gap
UNION ALL
SELECT
    question,
    answer,
    NULL AS unweighted_answer
FROM counts;
