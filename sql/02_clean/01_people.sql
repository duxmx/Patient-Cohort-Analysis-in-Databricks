-- One row per person in NHANES 2011-2014, with survey codes turned into words.
-- Codes are listed in codelists/survey_codes.csv. Any other code, including
-- "refused" and "don't know", becomes NULL.
CREATE OR REPLACE TABLE workspace.nhanes_clean.people AS
WITH demo AS (
    SELECT
        seqn,
        '2011-2012' AS cycle,
        ridstatr,
        ridageyr,
        riagendr,
        ridreth3,
        dmdeduc2,
        indfmpir,
        wtmec2yr,
        sdmvstra,
        sdmvpsu
    FROM workspace.nhanes_raw.demo_g
    UNION ALL
    SELECT
        seqn,
        '2013-2014' AS cycle,
        ridstatr,
        ridageyr,
        riagendr,
        ridreth3,
        dmdeduc2,
        indfmpir,
        wtmec2yr,
        sdmvstra,
        sdmvpsu
    FROM workspace.nhanes_raw.demo_h
),

cfq AS (
    SELECT
        seqn,
        cfdds,
        cfdcsr,
        cfdast
    FROM workspace.nhanes_raw.cfq_g
    UNION ALL
    SELECT
        seqn,
        cfdds,
        cfdcsr,
        cfdast
    FROM workspace.nhanes_raw.cfq_h
),

diq AS (
    SELECT
        seqn,
        diq010
    FROM workspace.nhanes_raw.diq_g
    UNION ALL
    SELECT
        seqn,
        diq010
    FROM workspace.nhanes_raw.diq_h
),

ghb AS (
    SELECT
        seqn,
        lbxgh
    FROM workspace.nhanes_raw.ghb_g
    UNION ALL
    SELECT
        seqn,
        lbxgh
    FROM workspace.nhanes_raw.ghb_h
),

bpq AS (
    SELECT
        seqn,
        bpq020
    FROM workspace.nhanes_raw.bpq_g
    UNION ALL
    SELECT
        seqn,
        bpq020
    FROM workspace.nhanes_raw.bpq_h
),

mcq AS (
    SELECT
        seqn,
        mcq160b,
        mcq160c,
        mcq160d,
        mcq160e,
        mcq160f
    FROM workspace.nhanes_raw.mcq_g
    UNION ALL
    SELECT
        seqn,
        mcq160b,
        mcq160c,
        mcq160d,
        mcq160e,
        mcq160f
    FROM workspace.nhanes_raw.mcq_h
),

smq AS (
    SELECT
        seqn,
        smq020,
        smq040
    FROM workspace.nhanes_raw.smq_g
    UNION ALL
    SELECT
        seqn,
        smq020,
        smq040
    FROM workspace.nhanes_raw.smq_h
)

SELECT
    CAST(demo.seqn AS BIGINT) AS seqn,
    demo.cycle,
    demo.ridstatr = 2 AS examined,
    CAST(demo.sdmvstra AS INT) AS stratum,
    CAST(demo.sdmvpsu AS INT) AS psu,
    -- Each cycle's weights add up to the whole population, so two cycles are halved.
    demo.wtmec2yr / 2 AS weight,
    CAST(demo.ridageyr AS INT) AS age,
    CASE demo.riagendr WHEN 1 THEN 'male' WHEN 2 THEN 'female' END AS sex,
    CASE demo.ridreth3
        WHEN 1 THEN 'Mexican American'
        WHEN 2 THEN 'Other Hispanic'
        WHEN 3 THEN 'Non-Hispanic White'
        WHEN 4 THEN 'Non-Hispanic Black'
        WHEN 6 THEN 'Non-Hispanic Asian'
        WHEN 7 THEN 'Other or multiracial'
    END AS race,
    CASE demo.dmdeduc2
        WHEN 1 THEN '1 Less than 9th grade'
        WHEN 2 THEN '2 9th to 11th grade'
        WHEN 3 THEN '3 High school or GED'
        WHEN 4 THEN '4 Some college or AA'
        WHEN 5 THEN '5 College graduate'
    END AS education,
    demo.indfmpir AS income_ratio,
    CASE
        WHEN smq.smq020 = 2 THEN 'never'
        WHEN smq.smq020 = 1 AND smq.smq040 IN (1, 2) THEN 'current'
        WHEN smq.smq020 = 1 AND smq.smq040 = 3 THEN 'former'
    END AS smoking,
    CASE diq.diq010 WHEN 1 THEN 'yes' WHEN 2 THEN 'no' WHEN 3 THEN 'borderline' END
        AS doctor_answer,
    ghb.lbxgh AS hba1c,
    CASE bpq.bpq020 WHEN 1 THEN TRUE WHEN 2 THEN FALSE END AS high_blood_pressure,
    -- Heart failure, coronary heart disease, angina or heart attack. "No" needs four
    -- clear answers. One "yes" is enough for "yes".
    CASE
        WHEN 1 IN (mcq.mcq160b, mcq.mcq160c, mcq.mcq160d, mcq.mcq160e) THEN TRUE
        WHEN
            mcq.mcq160b = 2 AND mcq.mcq160c = 2 AND mcq.mcq160d = 2 AND mcq.mcq160e = 2
            THEN FALSE
    END AS heart_disease,
    CASE mcq.mcq160f WHEN 1 THEN TRUE WHEN 2 THEN FALSE END AS stroke,
    cfq.cfdds AS digit_symbol,
    cfq.cfdcsr AS delayed_recall,
    cfq.cfdast AS animal_fluency
FROM demo
-- LEFT JOIN keeps people who are missing from a file, such as anyone under 60 in cfq.
LEFT JOIN cfq ON demo.seqn = cfq.seqn
LEFT JOIN diq ON demo.seqn = diq.seqn
LEFT JOIN ghb ON demo.seqn = ghb.seqn
LEFT JOIN bpq ON demo.seqn = bpq.seqn
LEFT JOIN mcq ON demo.seqn = mcq.seqn
LEFT JOIN smq ON demo.seqn = smq.seqn;
