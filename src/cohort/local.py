"""Run the whole analysis without Databricks and save the results as CSV files.

Usage: python -m cohort.local data/raw results

Uses the same SQL files and the same Python as the notebooks, with DuckDB in place of
Databricks. The saved tables are summaries. They hold no rows about individual people
and no counts for the categories in Tables 1 and 4, because some groups are small.
"""

import sys
from pathlib import Path

import duckdb
import pandas as pd

from cohort.checks import check_attrition, check_people
from cohort.explorer import explore
from cohort.models import all_tables
from cohort.nhanes import check, raw_files, read_xpt
from cohort.sql import COHORT_FILES, read_sql

SQL = Path(__file__).parents[2] / "sql"


def build(raw: Path) -> duckdb.DuckDBPyConnection:
    """Load the raw files and run the cohort SQL."""
    con = duckdb.connect()
    con.execute("ATTACH ':memory:' AS workspace")
    for schema in ("raw", "clean", "analysis"):
        con.execute(f"CREATE SCHEMA workspace.nhanes_{schema}")
    for raw_file in raw_files():
        frame = read_xpt(raw / f"{raw_file.name}.XPT")
        check(frame, raw_file)
        con.register("frame", frame)
        table = f"workspace.nhanes_raw.{raw_file.name.lower()}"
        con.execute(f"CREATE TABLE {table} AS FROM frame")
        con.unregister("frame")
    for name in COHORT_FILES:
        con.execute(read_sql(SQL / name))
    return con


def publishable(table: pd.DataFrame) -> pd.DataFrame:
    """Remove category counts, from which a hidden small group could be worked out."""
    if "row" not in table:
        return table
    return table.assign(n=table["n"].where(~table["row"].str.endswith("%")).astype("Int64"))


def main(raw: Path, out: Path) -> None:
    con = build(raw)
    people = con.execute("FROM workspace.nhanes_analysis.people").df()
    attrition = con.execute("FROM workspace.nhanes_analysis.attrition ORDER BY step").df()
    problems = check_people(people) or check_attrition(attrition, people)
    if problems:
        raise ValueError("\n".join(problems))
    out.mkdir(exist_ok=True)
    tables = {"attrition": attrition} | all_tables(people) | {"explorer": explore(people)}
    for name, table in tables.items():
        path = out / f"{name}.csv"
        publishable(table).to_csv(path, index=False, float_format="%.4f", lineterminator="\n")
        print("wrote", path)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
