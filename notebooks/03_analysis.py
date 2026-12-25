# Databricks notebook source
# MAGIC %md
# MAGIC # Analysis
# MAGIC Runs exactly what `docs/study-plan.md` sets out and saves Tables 1 to 5.
# MAGIC Also saves the explorer table, which was added after the results were seen.
# MAGIC Stops first if the analysis table fails its checks.

# COMMAND ----------

import sys
from pathlib import Path

sys.path.append(str(Path.cwd().parent / "src"))

from cohort.checks import check_people
from cohort.explorer import explore
from cohort.models import all_tables

people = spark.table("workspace.nhanes_analysis.people").toPandas()
problems = check_people(people)
if problems:
    raise ValueError("\n".join(problems))

# COMMAND ----------

for name, table in (all_tables(people) | {"explorer": explore(people)}).items():
    target = f"workspace.nhanes_analysis.{name}"
    writer = spark.createDataFrame(table).write.mode("overwrite")
    writer.option("overwriteSchema", "true").saveAsTable(target)
    print(target)
    display(table)
