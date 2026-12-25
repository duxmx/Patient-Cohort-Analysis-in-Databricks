"""Run the cohort SQL on a few made-up people, one for each rule in the study plan."""

from pathlib import Path

import duckdb
import pandas as pd
import pytest

from cohort.sql import COHORT_FILES, read_sql

SQL = Path(__file__).parents[1] / "sql"
FILES = {
    "demo": "RIDSTATR RIDAGEYR RIAGENDR RIDRETH3 DMDEDUC2 INDFMPIR WTMEC2YR SDMVSTRA SDMVPSU",
    "cfq": "CFDDS CFDCSR CFDAST",
    "diq": "DIQ010",
    "ghb": "LBXGH",
    "bpq": "BPQ020",
    "mcq": "MCQ160B MCQ160C MCQ160D MCQ160E MCQ160F",
    "smq": "SMQ020 SMQ040",
}
BASE = {
    "RIDSTATR": 2, "RIDAGEYR": 70, "RIAGENDR": 2, "RIDRETH3": 3, "DMDEDUC2": 3,
    "INDFMPIR": 2.5, "WTMEC2YR": 1000, "SDMVSTRA": 90, "SDMVPSU": 1, "CFDDS": 50,
    "CFDCSR": 5, "CFDAST": 15, "DIQ010": 2, "LBXGH": 5.5, "BPQ020": 2, "MCQ160B": 2,
    "MCQ160C": 2, "MCQ160D": 2, "MCQ160E": 2, "MCQ160F": 2, "SMQ020": 2, "SMQ040": None,
}  # fmt: skip


def build(*changes: dict[str, float | None]) -> pd.DataFrame:
    """Build the analysis table for one person per set of changes to an ordinary person."""
    con = duckdb.connect()
    con.execute("ATTACH ':memory:' AS workspace")
    for schema in ("raw", "clean", "analysis"):
        con.execute(f"CREATE SCHEMA workspace.nhanes_{schema}")
    people = pd.DataFrame([{"SEQN": i} | BASE | c for i, c in enumerate(changes)]).astype(float)
    for file, columns in FILES.items():
        frame = people[["SEQN", *columns.split()]]
        if file == "cfq":
            frame = frame[people["RIDAGEYR"] >= 60]
        for cycle, part in (("g", frame), ("h", frame[:0])):
            con.register("part", part)
            con.execute(f"CREATE TABLE workspace.nhanes_raw.{file}_{cycle} AS FROM part")
            con.unregister("part")
    for name in COHORT_FILES:
        con.execute(read_sql(SQL / name))
    table = con.execute("FROM workspace.nhanes_analysis.people ORDER BY seqn").df()
    return table.astype(object).where(table.notna(), None)


@pytest.mark.parametrize(
    ("doctor", "hba1c", "expected"),
    [
        (1, 5.5, True),
        (1, None, True),
        (2, 6.5, True),
        (2, 6.4, False),
        (2, None, False),
        (3, 6.5, True),
        (3, 5.5, False),
        (3, None, None),
        (9, 7.0, True),
        (9, 5.5, False),
        (9, None, None),
        (None, None, None),
    ],
)
def test_diabetes_follows_the_study_plan(
    doctor: float | None, hba1c: float | None, expected: bool | None
) -> None:
    assert build({"DIQ010": doctor, "LBXGH": hba1c}).loc[0, "diabetes"] == expected


def test_first_exclusion_reason_applies_and_nobody_examined_is_lost() -> None:
    people = build(
        {},
        {"RIDAGEYR": 59},
        {"CFDDS": None, "DIQ010": 9, "LBXGH": None},
        {"DIQ010": 9, "LBXGH": None},
        {"RIDSTATR": 1},
        {"CFDDS": 0},
    )
    assert people["exclusion_reason"].tolist() == [
        None,
        "under 60",
        "no Digit Symbol score",
        "diabetes status unknown",
        None,
    ]
    assert people["in_cohort"].tolist() == [True, False, False, False, True]


def test_refused_and_unknown_codes_become_missing() -> None:
    codes = {"BPQ020": 9, "MCQ160F": 7, "DMDEDUC2": 9, "SMQ020": 7}
    row = build(codes | {"MCQ160B": 9}).loc[0]
    for column in ("high_blood_pressure", "stroke", "education", "smoking", "heart_disease"):
        assert row[column] is None


def test_one_yes_is_enough_for_heart_disease() -> None:
    assert build({"MCQ160B": 9, "MCQ160E": 1}).loc[0, "heart_disease"] is True


def test_weights_are_halved() -> None:
    assert build({}).loc[0, "weight"] == 500
