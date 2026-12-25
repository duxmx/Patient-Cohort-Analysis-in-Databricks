# Databricks notebook source
# MAGIC %md
# MAGIC # Check the analysis table
# MAGIC Run after the SQL in `sql/02_clean` and `sql/03_cohort`. Stops if anything is wrong.

# COMMAND ----------

import sys
from pathlib import Path

sys.path.append(str(Path.cwd().parent / "src"))

from cohort.checks import check_attrition, check_people

people = spark.table("workspace.nhanes_analysis.people").toPandas()
attrition = spark.table("workspace.nhanes_analysis.attrition").orderBy("step").toPandas()

# COMMAND ----------

problems = check_people(people)
if not problems:
    problems = check_attrition(attrition, people)
if problems:
    raise ValueError("\n".join(problems))
print(
    f"All checks passed: {len(people):,} people, {int(people['in_cohort'].sum()):,} in the cohort"
)
