# Databricks notebook source
# MAGIC %md
# MAGIC # Analysis
# MAGIC Runs exactly what `docs/study-plan.md` sets out and saves the results as tables.
# MAGIC Stops first if the analysis table fails its checks.

# COMMAND ----------

import sys
from pathlib import Path

sys.path.append(str(Path.cwd().parent / "src"))

from cohort.checks import check_people
from cohort.models import complete, count_choices, describe, run_models, run_sensitivity

people = spark.table("workspace.nhanes_analysis.people").toPandas()
problems = check_people(people)
if problems:
    raise ValueError("\n".join(problems))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Table 5: people each choice affects. Table 1: the cohort. Table 4: included and excluded

# COMMAND ----------

cohort = people["in_cohort"].astype(bool)
diabetes = people["diabetes"].eq(True)
older = people["age"] >= 60
used = complete(people)

table_5 = count_choices(people)
table_1 = describe(people, {"Diabetes": cohort & diabetes, "No diabetes": cohort & ~diabetes})
table_4 = describe(people, {"In the models": used, "Left out": older & ~used})
display(table_5)
display(table_1)
display(table_4)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Table 2: difference in score, diabetes minus no diabetes. Table 3: sensitivity checks

# COMMAND ----------

table_2 = run_models(people)
table_3 = run_sensitivity(people)
display(table_2)
display(table_3)

# COMMAND ----------

for number, table in enumerate([table_1, table_2, table_3, table_4, table_5], start=1):
    target = f"workspace.nhanes_analysis.table_{number}"
    spark.createDataFrame(table).write.mode("overwrite").saveAsTable(target)
