-- SYNTHETIC DATA. One row per claim record that carries the lupus code, ICD-9 710.0.
-- Codes are stored without the point. IN gives NULL, not FALSE, when no code matches and
-- some are empty, so COALESCE turns that into FALSE.
CREATE OR REPLACE TABLE workspace.synpuf_clean.lupus_claims AS
WITH claims AS (
    SELECT
        desynpuf_id AS person_id,
        clm_id AS claim_id,
        'inpatient' AS setting,
        CAST(
            CONCAT(
                SUBSTRING(clm_from_dt, 1, 4), '-',
                SUBSTRING(clm_from_dt, 5, 2), '-',
                SUBSTRING(clm_from_dt, 7, 2)
            ) AS DATE
        ) AS claim_date,
        COALESCE(
            '7100' IN (
                icd9_dgns_cd_1,
                icd9_dgns_cd_2,
                icd9_dgns_cd_3,
                icd9_dgns_cd_4,
                icd9_dgns_cd_5,
                icd9_dgns_cd_6,
                icd9_dgns_cd_7,
                icd9_dgns_cd_8,
                icd9_dgns_cd_9,
                icd9_dgns_cd_10
            ), FALSE
        ) AS lupus_diagnosis,
        COALESCE(admtng_icd9_dgns_cd = '7100', FALSE) AS lupus_admitting
    FROM workspace.synpuf_raw.inpatient
    UNION ALL
    SELECT
        desynpuf_id AS person_id,
        clm_id AS claim_id,
        'outpatient' AS setting,
        CAST(
            CONCAT(
                SUBSTRING(clm_from_dt, 1, 4), '-',
                SUBSTRING(clm_from_dt, 5, 2), '-',
                SUBSTRING(clm_from_dt, 7, 2)
            ) AS DATE
        ) AS claim_date,
        COALESCE(
            '7100' IN (
                icd9_dgns_cd_1,
                icd9_dgns_cd_2,
                icd9_dgns_cd_3,
                icd9_dgns_cd_4,
                icd9_dgns_cd_5,
                icd9_dgns_cd_6,
                icd9_dgns_cd_7,
                icd9_dgns_cd_8,
                icd9_dgns_cd_9,
                icd9_dgns_cd_10
            ), FALSE
        ) AS lupus_diagnosis,
        COALESCE(admtng_icd9_dgns_cd = '7100', FALSE) AS lupus_admitting
    FROM workspace.synpuf_raw.outpatient
    UNION ALL
    SELECT
        desynpuf_id AS person_id,
        clm_id AS claim_id,
        'carrier' AS setting,
        CAST(
            CONCAT(
                SUBSTRING(clm_from_dt, 1, 4), '-',
                SUBSTRING(clm_from_dt, 5, 2), '-',
                SUBSTRING(clm_from_dt, 7, 2)
            ) AS DATE
        ) AS claim_date,
        COALESCE(
            '7100' IN (
                icd9_dgns_cd_1,
                icd9_dgns_cd_2,
                icd9_dgns_cd_3,
                icd9_dgns_cd_4,
                icd9_dgns_cd_5,
                icd9_dgns_cd_6,
                icd9_dgns_cd_7,
                icd9_dgns_cd_8,
                line_icd9_dgns_cd_1,
                line_icd9_dgns_cd_2,
                line_icd9_dgns_cd_3,
                line_icd9_dgns_cd_4,
                line_icd9_dgns_cd_5,
                line_icd9_dgns_cd_6,
                line_icd9_dgns_cd_7,
                line_icd9_dgns_cd_8,
                line_icd9_dgns_cd_9,
                line_icd9_dgns_cd_10,
                line_icd9_dgns_cd_11,
                line_icd9_dgns_cd_12,
                line_icd9_dgns_cd_13
            ), FALSE
        ) AS lupus_diagnosis,
        FALSE AS lupus_admitting
    FROM workspace.synpuf_raw.carrier_a
    UNION ALL
    SELECT
        desynpuf_id AS person_id,
        clm_id AS claim_id,
        'carrier' AS setting,
        CAST(
            CONCAT(
                SUBSTRING(clm_from_dt, 1, 4), '-',
                SUBSTRING(clm_from_dt, 5, 2), '-',
                SUBSTRING(clm_from_dt, 7, 2)
            ) AS DATE
        ) AS claim_date,
        COALESCE(
            '7100' IN (
                icd9_dgns_cd_1,
                icd9_dgns_cd_2,
                icd9_dgns_cd_3,
                icd9_dgns_cd_4,
                icd9_dgns_cd_5,
                icd9_dgns_cd_6,
                icd9_dgns_cd_7,
                icd9_dgns_cd_8,
                line_icd9_dgns_cd_1,
                line_icd9_dgns_cd_2,
                line_icd9_dgns_cd_3,
                line_icd9_dgns_cd_4,
                line_icd9_dgns_cd_5,
                line_icd9_dgns_cd_6,
                line_icd9_dgns_cd_7,
                line_icd9_dgns_cd_8,
                line_icd9_dgns_cd_9,
                line_icd9_dgns_cd_10,
                line_icd9_dgns_cd_11,
                line_icd9_dgns_cd_12,
                line_icd9_dgns_cd_13
            ), FALSE
        ) AS lupus_diagnosis,
        FALSE AS lupus_admitting
    FROM workspace.synpuf_raw.carrier_b
)

SELECT
    person_id,
    claim_id,
    setting,
    claim_date,
    lupus_diagnosis,
    lupus_admitting
FROM claims
WHERE lupus_diagnosis OR lupus_admitting;
