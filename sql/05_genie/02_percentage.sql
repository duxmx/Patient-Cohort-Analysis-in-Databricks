-- What percentage of U.S. adults 60 and over have heart disease?
SELECT
    100.0 * SUM(CASE WHEN heart_disease THEN weight ELSE 0 END) / SUM(weight) AS percentage,
    COUNT(*) AS people_with_an_answer
FROM workspace.nhanes_analysis.people
WHERE age >= 60 AND heart_disease IS NOT NULL;
