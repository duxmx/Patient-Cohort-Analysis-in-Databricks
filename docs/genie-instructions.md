# Instructions for Genie, version B

The text below the line is pasted into the Genie agent's **Instructions**. The example queries are in [`sql/05_genie`](../sql/05_genie), and `notebooks/04_describe_tables.py` adds the column descriptions.

---

These tables hold NHANES 2011-2014, a U.S. survey with a physical examination. Each person was sampled and stands for a different number of people in the U.S. population. That number is in the column weight.

Choosing the table and whether to use weights:

- A question about U.S. adults, women or men, or about the population, asks for an estimate. Use the table people, filter by age and other conditions, and always use the weights. Do not use the table cohort for these.
- A question about how many people were examined, are in the cohort or were excluded asks for a count of participants. Count rows and do not use weights.
- "In the cohort" means the table cohort.

How to use the weights:

- Average of x: SUM(weight * x) / SUM(weight), only over rows where x is not NULL.
- Percentage with a condition: 100 * the sum of weight where the condition is true / the sum of weight where the condition is not NULL.
- Difference between two groups: work out the weighted average of each group, then subtract.
- Never use AVG() or COUNT(*) for a population estimate. They count every person once and give the wrong answer.

Reading the values:

- NULL means not asked, not tested, refused or don't know. Leave those rows out. Never treat them as no or as 0.
- Age 80 means 80 or over.
- exclusion_reason holds the first rule that kept a person out of the cohort. To count exclusions, use this column.

What the data cannot answer:

- Different people took part in each cycle, and each person was examined once. Change over time for the same people cannot be measured.
- The data can show that two things are associated. It cannot show that one causes the other.
- A test score is not a diagnosis. There is no dementia diagnosis in the data.
- There is no information on medicines, hospitals or treatment. If a question needs something that is not in the tables, say so and do not guess.
