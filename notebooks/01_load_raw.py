# Databricks notebook source
# MAGIC %md
# MAGIC # Load the raw tables
# MAGIC Reads the 14 CDC files from the volume and saves each one as a table with the
# MAGIC same rows, columns and values. Stops if a row count differs from CDC's codebook.

# COMMAND ----------

import sys
from pathlib import Path

sys.path.append(str(Path.cwd().parent / "src"))

from cohort.nhanes import check, raw_files, read_xpt

VOLUME = Path("/Volumes/workspace/nhanes_raw/files")

# COMMAND ----------

for raw_file in raw_files():
    frame = read_xpt(VOLUME / f"{raw_file.name}.XPT")
    check(frame, raw_file)
    table = f"workspace.nhanes_raw.{raw_file.name.lower()}"
    spark.createDataFrame(frame).write.mode("overwrite").saveAsTable(table)
    print(f"{table}: {spark.table(table).count():,} rows, CDC lists {raw_file.cdc_rows:,}")
