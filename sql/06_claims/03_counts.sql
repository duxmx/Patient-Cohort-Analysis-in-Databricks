-- SYNTHETIC DATA. Every count in docs/claims.md. No rates: these are not real people.
CREATE OR REPLACE TABLE workspace.synpuf_analysis.counts AS
SELECT
    1 AS line,
    'definition' AS part,
    'A, broad' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_a
UNION ALL
SELECT
    2 AS line,
    'definition' AS part,
    'B, common' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_b
UNION ALL
SELECT
    3 AS line,
    'definition' AS part,
    'C, strict' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_c
UNION ALL
SELECT
    4 AS line,
    'overlap' AS part,
    'A only' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_a AND NOT definition_b AND NOT definition_c
UNION ALL
SELECT
    5 AS line,
    'overlap' AS part,
    'A and B, not C' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_b AND NOT definition_c
UNION ALL
SELECT
    6 AS line,
    'overlap' AS part,
    'A and C, not B' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_c AND NOT definition_b
UNION ALL
SELECT
    7 AS line,
    'overlap' AS part,
    'All three' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_b AND definition_c
UNION ALL
SELECT
    8 AS line,
    'steps to B' AS part,
    'In the 2008 file' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
UNION ALL
SELECT
    9 AS line,
    'steps to B' AS part,
    'Has the code (A)' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_a
UNION ALL
SELECT
    10 AS line,
    'steps to B' AS part,
    'Inpatient claim, or two outpatient dates' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_b_no_gap
UNION ALL
SELECT
    11 AS line,
    'steps to B' AS part,
    'Outpatient dates at least 30 days apart (B)' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_b
UNION ALL
SELECT
    12 AS line,
    'steps to C' AS part,
    'In the 2008 file' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
UNION ALL
SELECT
    13 AS line,
    'steps to C' AS part,
    'Has the code (A)' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_a
UNION ALL
SELECT
    14 AS line,
    'steps to C' AS part,
    'Three or more dates' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_c_no_drug
UNION ALL
SELECT
    15 AS line,
    'steps to C' AS part,
    'Filled an antimalarial (C)' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_c
UNION ALL
SELECT
    16 AS line,
    'effect of choices' AS part,
    'Admitting diagnosis only, so not in A' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE admitting_diagnosis_only
UNION ALL
SELECT
    17 AS line,
    'effect of choices' AS part,
    'In A with no drug coverage in the file' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_a AND drug_coverage_months = 0
UNION ALL
SELECT
    18 AS line,
    'effect of choices' AS part,
    'In A with an antimalarial but fewer than three dates' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_a AND antimalarial_fills >= 1 AND NOT definition_c_no_drug
UNION ALL
SELECT
    19 AS line,
    'data check' AS part,
    'In A with the code on one date only' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_a AND lupus_dates = 1
UNION ALL
SELECT
    20 AS line,
    'data check' AS part,
    'In A with an antimalarial' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE definition_a AND antimalarial_fills >= 1
UNION ALL
SELECT
    21 AS line,
    'data check' AS part,
    'Not in A' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE NOT definition_a
UNION ALL
SELECT
    22 AS line,
    'data check' AS part,
    'Not in A with an antimalarial' AS item,
    COUNT(*) AS people
FROM workspace.synpuf_analysis.people
WHERE NOT definition_a AND antimalarial_fills >= 1;
