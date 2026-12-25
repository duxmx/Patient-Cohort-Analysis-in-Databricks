-- Everyone who was examined, with the study group marked and not cut out, so that the
-- survey design stays whole. The rules are in docs/study-plan.md.
CREATE OR REPLACE TABLE workspace.nhanes_analysis.people AS
WITH diabetes_status AS (
    SELECT
        *,
        CASE
            WHEN doctor_answer = 'yes' THEN TRUE
            WHEN doctor_answer IN ('no', 'borderline') THEN FALSE
        END AS diabetes_diagnosed,
        -- The order matters. A missing HbA1c makes "hba1c >= 6.5" NULL, which CASE
        -- treats as not true, so those people move on to the next line.
        CASE
            WHEN doctor_answer = 'yes' OR hba1c >= 6.5 THEN TRUE
            WHEN doctor_answer = 'no' OR hba1c < 6.5 THEN FALSE
        END AS diabetes
    FROM workspace.nhanes_clean.people
    WHERE examined
),

exclusions AS (
    SELECT
        *,
        CASE
            WHEN age < 60 THEN 'under 60'
            WHEN digit_symbol IS NULL THEN 'no Digit Symbol score'
            WHEN diabetes IS NULL THEN 'diabetes status unknown'
        END AS exclusion_reason
    FROM diabetes_status
)

SELECT
    seqn,
    cycle,
    stratum,
    psu,
    weight,
    age,
    sex,
    race,
    education,
    income_ratio,
    smoking,
    diabetes,
    diabetes_diagnosed,
    high_blood_pressure,
    heart_disease,
    stroke,
    hba1c,
    digit_symbol,
    delayed_recall,
    animal_fluency,
    exclusion_reason IS NULL AS in_cohort,
    exclusion_reason
FROM exclusions;
