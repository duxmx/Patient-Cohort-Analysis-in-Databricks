-- SYNTHETIC DATA. One row per person in the 2008 file, marked with each lupus definition.
-- The definitions are explained in docs/claims-plan.md.
CREATE OR REPLACE TABLE workspace.synpuf_analysis.people AS
WITH lupus AS (
    -- Dates are counted once, so a visit billed twice is not two pieces of evidence.
    SELECT
        person_id,
        COUNT(DISTINCT CASE WHEN lupus_diagnosis THEN claim_date END) AS lupus_dates,
        COUNT(
            DISTINCT CASE WHEN lupus_diagnosis AND setting = 'inpatient' THEN claim_id END
        ) AS inpatient_claims,
        COUNT(
            DISTINCT CASE WHEN lupus_diagnosis AND setting <> 'inpatient' THEN claim_date END
        ) AS outpatient_dates,
        MIN(CASE WHEN lupus_diagnosis AND setting <> 'inpatient' THEN claim_date END)
            AS first_outpatient_date,
        MAX(CASE WHEN lupus_diagnosis AND setting <> 'inpatient' THEN claim_date END)
            AS last_outpatient_date
    FROM workspace.synpuf_clean.lupus_claims
    GROUP BY person_id
),

antimalarial AS (
    -- A semi-join: a drug code can never multiply the prescriptions.
    SELECT
        desynpuf_id AS person_id,
        COUNT(*) AS fills
    FROM workspace.synpuf_raw.prescriptions
    WHERE prod_srvc_id IN (SELECT codes.ndc FROM workspace.synpuf_raw.antimalarial_ndcs AS codes)
    GROUP BY desynpuf_id
),

counted AS (
    -- Everyone in the 2009 and 2010 files is also in the 2008 file.
    SELECT
        b08.desynpuf_id AS person_id,
        CAST(b08.plan_cvrg_mos_num AS INT)
        + COALESCE(CAST(b09.plan_cvrg_mos_num AS INT), 0)
        + COALESCE(CAST(b10.plan_cvrg_mos_num AS INT), 0) AS drug_coverage_months,
        lupus.person_id IS NOT NULL AS any_lupus_code,
        COALESCE(lupus.lupus_dates, 0) AS lupus_dates,
        COALESCE(lupus.inpatient_claims, 0) AS inpatient_claims,
        COALESCE(lupus.outpatient_dates, 0) AS outpatient_dates,
        -- The first and last dates are 30 days apart exactly when some pair of dates is.
        COALESCE(
            lupus.last_outpatient_date >= lupus.first_outpatient_date + INTERVAL 30 DAYS,
            FALSE
        ) AS outpatient_30_days_apart,
        COALESCE(antimalarial.fills, 0) AS antimalarial_fills
    FROM workspace.synpuf_raw.beneficiary_2008 AS b08
    LEFT JOIN workspace.synpuf_raw.beneficiary_2009 AS b09
        ON b08.desynpuf_id = b09.desynpuf_id
    LEFT JOIN workspace.synpuf_raw.beneficiary_2010 AS b10
        ON b08.desynpuf_id = b10.desynpuf_id
    LEFT JOIN lupus ON b08.desynpuf_id = lupus.person_id
    LEFT JOIN antimalarial ON b08.desynpuf_id = antimalarial.person_id
)

SELECT
    person_id,
    drug_coverage_months,
    lupus_dates,
    inpatient_claims,
    outpatient_dates,
    outpatient_30_days_apart,
    antimalarial_fills,
    any_lupus_code AND lupus_dates = 0 AS admitting_diagnosis_only,
    lupus_dates >= 1 AS definition_a,
    inpatient_claims >= 1 OR outpatient_30_days_apart AS definition_b,
    lupus_dates >= 3 AND antimalarial_fills >= 1 AS definition_c,
    inpatient_claims >= 1 OR outpatient_dates >= 2 AS definition_b_no_gap,
    lupus_dates >= 3 AS definition_c_no_drug
FROM counted;
