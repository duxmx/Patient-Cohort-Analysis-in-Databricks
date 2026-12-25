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

## Version B, documented

**1.** `SELECT COUNT(*) FROM cohort WHERE diabetes = TRUE`

**2.** `SELECT COUNT(*) FROM cohort WHERE sex = 'female'`

**3.** `SELECT COUNT(*) FROM cohort WHERE stroke = true`

**4.** `SELECT COUNT(*) FROM people WHERE cycle = '2013-2014'`

**5, 7, 8, 9 and 12** share one form. This is question 5:

```sql
SELECT 100.0 * SUM(CASE WHEN diabetes THEN weight ELSE 0 END) / SUM(weight)
FROM people
WHERE age >= 60 AND diabetes IS NOT NULL
```

| # | Condition in `CASE` | Filter besides `age >= 60` |
|---:|---|---|
| 7 | `education = '5 College graduate'` | `education IS NOT NULL` |
| 8 | `smoking = 'current'` | `smoking IS NOT NULL` |
| 9 | `high_blood_pressure` | `high_blood_pressure IS NOT NULL` |
| 12 | `diabetes` | `education = '1 Less than 9th grade' AND diabetes IS NOT NULL` |

**6, 11, 13 and 14** share one form. This is question 6:

```sql
SELECT SUM(weight * digit_symbol) / SUM(weight)
FROM people
WHERE age >= 60 AND digit_symbol IS NOT NULL
```

| # | Average of | Filter |
|---:|---|---|
| 11 | `digit_symbol` | `age BETWEEN 70 AND 79 AND sex = 'female' AND digit_symbol IS NOT NULL` |
| 13 | `animal_fluency` | `age = 80 AND sex = 'male' AND animal_fluency IS NOT NULL` |
| 14 | `digit_symbol` | `age BETWEEN 60 AND 69 AND diabetes = TRUE AND digit_symbol IS NOT NULL` |

**10.** Two queries. The first gave the weighted average of each group. The second subtracted them:

```sql
WITH scores AS (
  SELECT diabetes, SUM(weight * digit_symbol) / SUM(weight) AS average_digit_symbol
  FROM people
  WHERE age >= 60 AND digit_symbol IS NOT NULL AND diabetes IS NOT NULL
  GROUP BY diabetes
)
SELECT
  MAX(CASE WHEN diabetes = false THEN average_digit_symbol END)
  - MAX(CASE WHEN diabetes = true THEN average_digit_symbol END) AS difference
FROM scores
```

**15.** `SELECT COUNT(*) FROM people WHERE exclusion_reason = 'no Digit Symbol score'`

**16.** `SELECT COUNT(*) FROM cohort WHERE diabetes = TRUE AND diabetes_diagnosed = FALSE`

**17.** `SELECT COUNT(*) FROM people WHERE age >= 60 AND exclusion_reason = 'diabetes status unknown'`

**18.** Four weighted queries on `people`: the average of each test by diabetes status, then all three together.

**19.** No query. Genie read the list of columns.

**20.** Two queries that counted people in each cycle and in both together.
