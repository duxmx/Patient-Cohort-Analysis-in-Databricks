-- How many people remain after each rule in docs/study-plan.md.
CREATE OR REPLACE TABLE workspace.nhanes_analysis.attrition AS
WITH steps AS (
    SELECT
        1 AS step,
        'In the 2011-2014 files' AS rule,
        COUNT(*) AS people_left
    FROM workspace.nhanes_clean.people
    UNION ALL
    SELECT
        2 AS step,
        'Examined' AS rule,
        COUNT(*) AS people_left
    FROM workspace.nhanes_analysis.people
    UNION ALL
    SELECT
        3 AS step,
        'Aged 60 or over' AS rule,
        COUNT(*) AS people_left
    FROM workspace.nhanes_analysis.people
    WHERE age >= 60
    UNION ALL
    SELECT
        4 AS step,
        'Has a Digit Symbol score' AS rule,
        COUNT(*) AS people_left
    FROM workspace.nhanes_analysis.people
    WHERE age >= 60 AND digit_symbol IS NOT NULL
    UNION ALL
    SELECT
        5 AS step,
        'Diabetes status known (cohort)' AS rule,
        COUNT(*) AS people_left
    FROM workspace.nhanes_analysis.cohort
    UNION ALL
    SELECT
        6 AS step,
        'Has every covariate (models)' AS rule,
        COUNT(*) AS people_left
    FROM workspace.nhanes_analysis.cohort
    WHERE
        education IS NOT NULL
        AND smoking IS NOT NULL
        AND high_blood_pressure IS NOT NULL
        AND heart_disease IS NOT NULL
        AND stroke IS NOT NULL
)

SELECT
    step,
    rule,
    people_left,
    COALESCE(LAG(people_left) OVER (ORDER BY step) - people_left, 0) AS removed
FROM steps;
