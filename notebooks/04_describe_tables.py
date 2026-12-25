# Databricks notebook source
# MAGIC %md
# MAGIC # Describe the tables for Genie
# MAGIC Adds the column descriptions from the data dictionary. Used for version B of the AI test.
# MAGIC Run it after `02_build_cohort`, which rebuilds the tables without descriptions.

# COMMAND ----------

import sys
from pathlib import Path

ROOT = Path.cwd().parent
sys.path.append(str(ROOT / "src"))

from cohort.describe import comment_statements
from cohort.sql import read_sql

for statement in comment_statements(ROOT / "docs" / "data-dictionary.md"):
    spark.sql(statement)

# Rebuild the view so that it takes the descriptions from the table.
spark.sql(read_sql(ROOT / "sql" / "03_cohort" / "02_cohort.sql"))

# COMMAND ----------

for name in ("people", "cohort"):
    fields = spark.table(f"workspace.nhanes_analysis.{name}").schema.fields
    missing = [f.name for f in fields if not f.metadata.get("comment")]
    if missing:
        raise ValueError(f"{name}: no description for {missing}")
    print(f"{name}: {len(fields)} columns described")
