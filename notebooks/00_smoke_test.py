# Databricks notebook source
# MAGIC %md
# MAGIC # Smoke test
# MAGIC Confirms that Python, SQL and the three project schemas work in this workspace.

# COMMAND ----------

import platform

print("Python", platform.python_version())

# COMMAND ----------

display(spark.sql("SHOW SCHEMAS IN workspace LIKE 'nhanes_*'"))
