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
from cohort.models import complete, describe, run_models

people = spark.table("workspace.nhanes_analysis.people").toPandas()
problems = check_people(people)
if problems:
    raise ValueError("\n".join(problems))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Table 1: the cohort. Table 4: people included and excluded

# COMMAND ----------

cohort = people["in_cohort"].astype(bool)
diabetes = people["diabetes"].eq(True)
older = people["age"] >= 60
used = complete(people)

table_1 = describe(people, {"Diabetes": cohort & diabetes, "No diabetes": cohort & ~diabetes})
table_4 = describe(people, {"In the models": used, "Left out": older & ~used})
display(table_1)
display(table_4)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Tables 2 and 3: difference in score, diabetes minus no diabetes

# COMMAND ----------

results = run_models(people)
display(results)

# COMMAND ----------

for name, table in {"table_1": table_1, "table_4": table_4, "model_results": results}.items():
    target = f"workspace.nhanes_analysis.{name}"
    spark.createDataFrame(table).write.mode("overwrite").saveAsTable(target)
