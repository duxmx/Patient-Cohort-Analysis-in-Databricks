"""The SQL files that build the cohort, in run order."""

from pathlib import Path

COHORT_FILES = [
    "02_clean/01_people.sql",
    "03_cohort/01_people.sql",
    "03_cohort/02_cohort.sql",
    "03_cohort/03_attrition.sql",
]


def read_sql(path: Path) -> str:
    """Read a file holding one statement, without its final semicolon."""
    return path.read_text(encoding="utf-8").strip().removesuffix(";")
