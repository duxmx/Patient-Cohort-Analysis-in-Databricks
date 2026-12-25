"""Run the planned analysis on made-up people whose true answer is known."""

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
