-- What is the average delayed recall score of U.S. adults 60 and over?
SELECT
    SUM(weight * delayed_recall) / SUM(weight) AS average_delayed_recall,
    COUNT(*) AS people_tested
FROM workspace.nhanes_analysis.people
WHERE age >= 60 AND delayed_recall IS NOT NULL;
