"""Scores by age, sex and education, for the web page and dashboard.

EXPLORATORY: added after the results were seen and not part of docs/study-plan.md. The
differences are not adjusted for anything.
"""

from itertools import product

import pandas as pd

from cohort.models import complete, difference
from cohort.survey import mean

OUTCOME = "digit_symbol"
ALL = "All"
# Both groups need this many people, or nothing is shown.
FEWEST = 30
AGES = {ALL: (60, 80), "60 to 69": (60, 69), "70 to 79": (70, 79), "80 and over": (80, 80)}
SEXES = {ALL: ["female", "male"], "Women": ["female"], "Men": ["male"]}
EDUCATION = {
    ALL: "12345",
    "Less than high school": "12",
    "High school or GED": "3",
    "Some college or more": "45",
}


def explore(people: pd.DataFrame) -> pd.DataFrame:
    """Compare average scores with and without diabetes in every combination of groups.

    Counts are rounded to the nearest 10, so that a hidden small group cannot be worked
    out by subtracting one count from another.
    """
    used = complete(people) & people[OUTCOME].notna()
    diabetes = people["diabetes"].eq(True)
    score = people[OUTCOME].astype(float)
    rows = []
    for (age, (low, high)), (sex, sexes), (school, codes) in product(
        AGES.items(), SEXES.items(), EDUCATION.items()
    ):
        inside = (
            used
            & people["age"].between(low, high)
            & people["sex"].isin(sexes)
            & people["education"].str[0].isin(list(codes))
        )
        row = {"age_group": age, "sex": sex, "education": school}
        enough = min((inside & diabetes).sum(), (inside & ~diabetes).sum()) >= FEWEST
        if enough:
            gap = difference(people, OUTCOME, [], among=inside)
            row |= {
                "people_about": round(inside.sum() / 10) * 10,
                "with_diabetes": mean(people, score, inside & diabetes)["estimate"],
                "without_diabetes": mean(people, score, inside & ~diabetes)["estimate"],
                "points_lower": -gap["estimate"],
                "low": -gap["high"],
                "high": -gap["low"],
            }
        rows.append(row | {"enough_people": bool(enough)})
    return pd.DataFrame(rows).astype({"people_about": "Int64"})
