-- The study population. Use it for counts. For estimates with standard errors, use
-- nhanes_analysis.people, which keeps the whole survey design.
CREATE OR REPLACE VIEW workspace.nhanes_analysis.cohort AS
SELECT * -- noqa: AM04
FROM workspace.nhanes_analysis.people
WHERE in_cohort;
