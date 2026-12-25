"""Run the planned analysis on made-up people whose true answer is known."""

import numpy as np
import pandas as pd
import pytest

from cohort.models import MODELS, complete, describe, difference, run_models


@pytest.fixture
def people() -> pd.DataFrame:
    """Diabetes lowers the score by exactly 3; education confounds the raw gap."""
    rng = np.random.default_rng(2014)
    n = 6_000
    levels = ["1 Less than 9th grade", "3 High school or GED", "5 College graduate"]
    school = rng.integers(0, 3, n)
    diabetes = rng.random(n) < 0.35 - 0.1 * school
    age = rng.integers(20, 81, n)
    frame = pd.DataFrame(
        {
            "stratum": rng.integers(1, 16, n),
            "psu": rng.integers(1, 3, n),
            "weight": rng.uniform(1_000, 50_000, n),
            "age": age,
            "sex": rng.choice(["female", "male"], n),
            "race": rng.choice(["Non-Hispanic White", "Non-Hispanic Black"], n),
            "education": np.array(levels)[school],
            "smoking": rng.choice(["never", "former", "current"], n),
            "high_blood_pressure": rng.random(n) < 0.5,
            "heart_disease": rng.random(n) < 0.2,
            "stroke": rng.random(n) < 0.1,
            "hba1c": rng.normal(6, 0.5, n),
            "diabetes": diabetes,
            "diabetes_diagnosed": diabetes,
            "in_cohort": age >= 60,
        }
    )
    score = 60 - 0.8 * (age - 70) + 8 * school - 3 * diabetes + rng.normal(0, 5, n)
    for outcome in ("digit_symbol", "delayed_recall", "animal_fluency"):
        frame[outcome] = score
    frame["stroke"] = frame["stroke"].astype(object)
    frame.loc[:49, "stroke"] = None
    return frame


def test_adjusting_for_education_recovers_the_true_difference(people: pd.DataFrame) -> None:
    raw = difference(people, "digit_symbol", [])
    adjusted = difference(people, "digit_symbol", MODELS["3. Plus education (main)"])
    assert raw["estimate"] < -4
    assert adjusted["low"] < -3 < adjusted["high"]
    assert adjusted["estimate"] == pytest.approx(-3, abs=0.5)


def test_every_model_uses_the_same_people(people: pd.DataFrame) -> None:
    results = run_models(people)
    assert len(results) == 16
    assert results["n"].nunique() == 1
    assert results["n"].iloc[0] == complete(people).sum()


def test_small_groups_are_hidden(people: pd.DataFrame) -> None:
    people.loc[people.index[people["in_cohort"]][:5], "race"] = "Other Hispanic"
    table = describe(people, {"cohort": people["in_cohort"]}).set_index("row")
    assert pd.isna(table.loc["race: Other Hispanic, %", "estimate"])
    assert pd.isna(table.loc["race: Other Hispanic, %", "n"])
    assert table.loc["smoking: never, %", "estimate"] > 0
