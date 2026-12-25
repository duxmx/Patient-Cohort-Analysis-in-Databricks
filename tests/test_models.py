"""Run the planned analysis on made-up people whose true answer is known."""

import numpy as np
import pandas as pd
import pytest

from cohort.models import (
    MODELS,
    complete,
    count_choices,
    describe,
    difference,
    run_models,
    run_sensitivity,
    untested_no,
)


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
            "income_ratio": np.where(rng.random(n) < 0.1, np.nan, rng.uniform(0, 5, n)),
            "hba1c": np.where(rng.random(n) < 0.05, np.nan, rng.normal(6, 0.5, n)),
            "diabetes": diabetes,
            "diabetes_diagnosed": diabetes,
            "in_cohort": age >= 60,
        }
    )
    score = 60 - 0.8 * (age - 70) + 8 * school - 3 * diabetes + rng.normal(0, 5, n)
    for outcome in ("digit_symbol", "delayed_recall", "animal_fluency"):
        frame[outcome] = score
    frame["stroke"] = frame["stroke"].astype(object)
    frame.loc[:199, "stroke"] = None
    return frame


def test_adjusting_for_education_recovers_the_true_difference(people: pd.DataFrame) -> None:
    raw = difference(people, "digit_symbol", [])
    adjusted = difference(people, "digit_symbol", MODELS["3. Plus education (main)"])
    assert raw["estimate"] < -4
    assert adjusted["low"] < -3 < adjusted["high"]
    assert adjusted["estimate"] == pytest.approx(-3, abs=0.5)


def test_every_model_uses_the_same_people(people: pd.DataFrame) -> None:
    results = run_models(people)
    assert len(results) == 12
    assert results["n"].nunique() == 1
    assert results["n"].iloc[0] == complete(people).sum()


def test_sensitivity_checks_use_the_right_people(people: pd.DataFrame) -> None:
    results = run_sensitivity(people)
    used = complete(people)
    sizes = results.groupby("check")["n"].unique().to_dict()
    assert len(results) == 13
    assert sizes["1. Doctor's diagnosis alone"].tolist() == [used.sum()]
    assert sizes['2. Without untested "no" answers'].tolist() == [
        (used & ~untested_no(people)).sum()
    ]
    assert sizes["3. Everyone available"].tolist() == [people["in_cohort"].sum()]
    assert sizes["4. Income"].tolist() == [(used & people["income_ratio"].notna()).sum()]
    assert len({int(n) for size in sizes.values() for n in size}) == 4


def test_untested_no_leaves_out_people_with_diabetes(people: pd.DataFrame) -> None:
    group = people[untested_no(people)]
    assert len(group) > 0
    assert group["hba1c"].isna().all()
    assert not group["diabetes"].any()
    assert group["in_cohort"].all()


def test_counts_add_up(people: pd.DataFrame) -> None:
    counts = count_choices(people).set_index("group")["people"]
    left_out = counts["Missing a Model 4 covariate, so not in the models"]
    assert left_out > 0
    assert counts["In the cohort"] - left_out == counts["In the models"]


def test_small_groups_are_hidden(people: pd.DataFrame) -> None:
    people.loc[people.index[people["in_cohort"]][:5], "race"] = "Other Hispanic"
    table = describe(people, {"cohort": people["in_cohort"]}).set_index("row")
    assert pd.isna(table.loc["race: Other Hispanic, %", "estimate"])
    assert pd.isna(table.loc["race: Other Hispanic, %", "n"])
    assert table.loc["smoking: never, %", "estimate"] > 0
