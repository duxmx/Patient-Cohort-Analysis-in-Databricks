"""Checks that the analysis table must pass. Each returns the problems it finds."""

import pandas as pd

YES_NO = [
    "diabetes",
    "diabetes_diagnosed",
    "high_blood_pressure",
    "heart_disease",
    "stroke",
]
COLUMNS = [
    "seqn",
    "cycle",
    "stratum",
    "psu",
    "weight",
    "age",
    "sex",
    "race",
    "education",
    "income_ratio",
    "smoking",
    *YES_NO,
    "hba1c",
    "digit_symbol",
    "delayed_recall",
    "animal_fluency",
    "in_cohort",
    "exclusion_reason",
]
REASONS = {"under 60", "no Digit Symbol score", "diabetes status unknown"}
RANGES = {
    "income_ratio": (0, 5),
    "digit_symbol": (0, 133),
    "delayed_recall": (0, 10),
    "animal_fluency": (0, 100),
}
EXAMINED = 19_151  # CDC codebooks, RIDSTATR = 2: 9,338 in 2011-12 and 9,813 in 2013-14


def check_people(people: pd.DataFrame, examined: int = EXAMINED) -> list[str]:
    """Check the table of everyone who was examined."""
    missing = [column for column in COLUMNS if column not in people]
    if missing:
        return [f"missing columns: {', '.join(missing)}"]

    problems = []

    def require(ok: bool, problem: str) -> None:
        if not ok:
            problems.append(problem)

    require(len(people) == examined, f"{len(people)} people, expected {examined} examined")
    require(people["seqn"].is_unique, "some people appear more than once")
    require(bool((people["weight"] > 0).all()), "some weights are missing, zero or negative")
    require(people[["stratum", "psu"]].notna().all(axis=None), "stratum or psu is missing")
    for column in YES_NO:
        values = set(people[column].dropna().unique())
        require(values <= {True, False}, f"{column} has values other than true and false")
    for column, (low, high) in RANGES.items():
        values = people[column].dropna()
        require(values.between(low, high).all(), f"{column} is outside {low} to {high}")

    inside = people[people["in_cohort"].astype(bool)]
    outside = people[~people["in_cohort"].astype(bool)]
    require(inside["age"].between(60, 80).all(), "cohort ages are outside 60 to 80")
    require(inside["digit_symbol"].notna().all(), "someone in the cohort has no Digit Symbol score")
    require(inside["diabetes"].notna().all(), "someone in the cohort has unknown diabetes status")
    require(
        inside["exclusion_reason"].isna().all(), "someone in the cohort has an exclusion reason"
    )
    require(set(outside["exclusion_reason"].dropna()) <= REASONS, "unexpected exclusion reasons")
    require(outside["exclusion_reason"].notna().all(), "someone excluded has no reason")
    return problems


def check_attrition(attrition: pd.DataFrame, people: pd.DataFrame) -> list[str]:
    """Check that each step of the attrition table follows from the one before."""
    problems = []
    remaining, removed = attrition["people_left"], attrition["removed"]
    if not (remaining.shift(1) - removed == remaining)[1:].all():
        problems.append("attrition steps do not add up")
    if int(people["in_cohort"].sum()) not in set(remaining):
        problems.append("the cohort size does not appear in the attrition table")
    return problems
