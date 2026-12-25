# Databricks notebook source
# MAGIC %md
# MAGIC # Build and check the cohort
# MAGIC Runs the SQL files in order, then checks the result. Stops if anything is wrong.

# COMMAND ----------

import sys
from pathlib import Path

ROOT = Path.cwd().parent
sys.path.append(str(ROOT / "src"))

from cohort.checks import check_attrition, check_people
from cohort.sql import COHORT_FILES, read_sql

for name in COHORT_FILES:
    spark.sql(read_sql(ROOT / "sql" / name))
    print("ran", name)

# COMMAND ----------

people = spark.table("workspace.nhanes_analysis.people").toPandas()
attrition = spark.table("workspace.nhanes_analysis.attrition").orderBy("step").toPandas()

problems = check_people(people)
if not problems:
    problems = check_attrition(attrition, people)
if problems:
    raise ValueError("\n".join(problems))
print(
    f"All checks passed: {len(people):,} people, {int(people['in_cohort'].sum()):,} in the cohort"
)
display(attrition)
