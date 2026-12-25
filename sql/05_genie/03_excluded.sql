-- How many people were excluded for being under 60?
SELECT COUNT(*) AS people_excluded
FROM workspace.nhanes_analysis.people
WHERE exclusion_reason = 'under 60';
