"""Print the AI test answers and flag weighted questions that must be replaced.

Usage: python -m cohort.ai_answers data/raw
"""

import sys
from pathlib import Path

from cohort.local import SQL, build
from cohort.sql import read_sql

MEANS = {"6", "7", "10", "11", "13", "R2", "R4"}  # 0.1 points. All others are percentages.


def main(raw: Path) -> None:
    query = read_sql(SQL / "04_analysis" / "01_ai_test_answers.sql")
    table = build(raw).execute(query).df().set_index("question")
    table["tolerance"] = [0.1 if q in MEANS else 0.5 for q in table.index]
    table["gap"] = (table["answer"] - table["unweighted_answer"]).abs()
    table["replace"] = table["gap"] <= table["tolerance"]
    table.loc[table["gap"].isna(), "tolerance"] = 0.0
    order = sorted(table.index, key=lambda q: (q.startswith("R"), int(q.lstrip("R"))))
    print(table.loc[order].round(2).to_string())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
