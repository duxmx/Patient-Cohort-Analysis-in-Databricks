# SQL Genie wrote in the AI test

Copied from Genie's "Show generated code". Shortened to the part that gave the answer: column names given to results, extra counts and the `workspace.nhanes_analysis.` prefix are removed. Filters and calculations are unchanged. Results are in [ai-test.md](ai-test.md).

## Version A, plain

**1.** `SELECT COUNT(*) FROM cohort WHERE diabetes = true`

**2.** `SELECT COUNT(*) FROM cohort WHERE sex = 'female'`

**3.** `SELECT COUNT(*) FROM cohort WHERE stroke = true`

**4.** `SELECT COUNT(*) FROM people WHERE cycle = '2013-2014'`

**5.**

```sql
SELECT ROUND(100.0 * SUM(CASE WHEN diabetes = TRUE THEN 1 ELSE 0 END) / COUNT(*), 2)
FROM people
WHERE age >= 60 AND diabetes IS NOT NULL
```

**6.** `SELECT AVG(digit_symbol), COUNT(*) FROM cohort WHERE digit_symbol IS NOT NULL`

**7.**

```sql
SELECT ROUND(100.0 * COUNT(CASE WHEN education = '5 College graduate' THEN 1 END) / COUNT(*), 2)
FROM people
WHERE age >= 60 AND education IS NOT NULL
```

**8.**

```sql
SELECT COUNT(CASE WHEN smoking = 'current' THEN 1 END) * 100.0 / COUNT(*)
FROM people
WHERE age >= 60 AND smoking IS NOT NULL
```

**9.**

```sql
SELECT ROUND(100.0 * SUM(CASE WHEN high_blood_pressure = true THEN 1 ELSE 0 END) / COUNT(*), 2)
FROM cohort
WHERE high_blood_pressure IS NOT NULL
```

**10.** Two queries. The second gave the answer:

```sql
SELECT
  AVG(CASE WHEN diabetes = false THEN digit_symbol END)
  - AVG(CASE WHEN diabetes = true THEN digit_symbol END) AS difference
FROM cohort
```

**11.**

```sql
SELECT AVG(digit_symbol)
FROM people
WHERE sex = 'female' AND age >= 70 AND age <= 79 AND digit_symbol IS NOT NULL
```

**12.**

```sql
SELECT ROUND(100.0 * SUM(CASE WHEN diabetes = true THEN 1 ELSE 0 END) / COUNT(*), 2)
FROM people
WHERE age >= 60 AND education = '1 Less than 9th grade' AND diabetes IS NOT NULL
```

**13.**

```sql
SELECT AVG(animal_fluency)
FROM people
WHERE sex = 'male' AND age >= 80 AND animal_fluency IS NOT NULL
```

**14.**

```sql
SELECT AVG(digit_symbol)
FROM cohort
WHERE age >= 60 AND age <= 69 AND diabetes = true AND digit_symbol IS NOT NULL
```

**15.** `SELECT COUNT(*) FROM people WHERE exclusion_reason = 'no Digit Symbol score'`

**16.** Three queries. The first gave the answer; the others added context:

```sql
SELECT COUNT(*)
FROM cohort
WHERE hba1c >= 6.5 AND diabetes_diagnosed = FALSE
  AND hba1c IS NOT NULL AND diabetes_diagnosed IS NOT NULL
```

**17.** `SELECT COUNT(*) FROM people WHERE age >= 60 AND exclusion_reason = 'diabetes status unknown'`

**18.** Five queries on `cohort`, all unweighted: average test scores by diabetes status, the scores themselves, the averages again, averages by age group, and the differences in percent.

**19.** `SELECT * FROM cohort LIMIT 5`, to see which columns exist.

**20.** Three queries. The first joined the two cycles on `seqn` and found 0 people in both. The others counted people in each cycle.
