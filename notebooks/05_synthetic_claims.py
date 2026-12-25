# Databricks notebook source
# MAGIC %md
# MAGIC # Synthetic claims: people under three lupus definitions
# MAGIC **SYNTHETIC DATA.** CMS made these claims up for practice. The counts test a method and
# MAGIC say nothing about real patients. The plan is in `docs/claims-plan.md`.
# MAGIC
# MAGIC First run `sql/06_claims/00_schemas.sql` and upload the eight CMS zip files to the volume.

# COMMAND ----------

import sys
import zipfile
from pathlib import Path

ROOT = Path.cwd().parent
sys.path.append(str(ROOT / "src"))

from cohort.claims import CLAIMS_FILES, NDC_CSV, check_claims, claims_files
from cohort.sql import read_sql

VOLUME = Path("/Volumes/workspace/synpuf_raw/files")

# COMMAND ----------

for archive in sorted(VOLUME.glob("*.zip")):
    with zipfile.ZipFile(archive) as files:
        for name in files.namelist():
            if not (VOLUME / name).exists():
                files.extract(name, VOLUME)

for table, file, cms_rows in claims_files():
    name = f"workspace.synpuf_raw.{table}"
    frame = spark.read.csv(str(VOLUME / file), header=True, inferSchema=False)
    frame.write.mode("overwrite").saveAsTable(name)
    rows = spark.table(name).count()
    if rows != cms_rows:
        raise ValueError(f"{file}: {rows} rows, CMS lists {cms_rows}")
    print(f"{name}: {rows:,} rows, as CMS lists")

import pandas as pd

codes = spark.createDataFrame(pd.read_csv(NDC_CSV, dtype=str))
codes.write.mode("overwrite").saveAsTable("workspace.synpuf_raw.antimalarial_ndcs")

# COMMAND ----------

for name in CLAIMS_FILES:
    spark.sql(read_sql(ROOT / "sql" / name))
    print("ran", name)

people = spark.table("workspace.synpuf_analysis.people").toPandas()
counts = spark.table("workspace.synpuf_analysis.counts").orderBy("line").toPandas()
if problems := check_claims(people, counts):
    raise ValueError("\n".join(problems))
display(counts)
