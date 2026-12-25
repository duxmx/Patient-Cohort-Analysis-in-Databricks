"""Check the survey formulas against samplics on made-up data."""

import warnings

import numpy as np
import pandas as pd
import pytest

from cohort.survey import dummies, fit_linear, mean

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from samplics.estimation import TaylorEstimator
    from samplics.regression import SurveyGLM
    from samplics.utils.types import ModelType, PopParam


@pytest.fixture
def people() -> pd.DataFrame:
    rng = np.random.default_rng(20111)
    n = 600
    frame = pd.DataFrame(
        {
            "stratum": rng.integers(1, 7, n),
            "psu": rng.integers(1, 4, n),
            "weight": rng.uniform(1_000, 50_000, n),
            "age": rng.integers(60, 81, n).astype(float),
            "group": rng.integers(0, 2, n).astype(float),
        }
    )
    frame["y"] = 100 - 0.7 * frame["age"] - 3 * frame["group"] + rng.normal(0, 8, n)
    return frame


def test_domain_mean_matches_samplics(people: pd.DataFrame) -> None:
    domain = people["age"] >= 70
    ours = mean(people, people["y"], domain)
    theirs = TaylorEstimator(PopParam.mean)
    theirs.estimate(
        y=people["y"],
        samp_weight=people["weight"],
        stratum=people["stratum"],
        psu=people["psu"],
        domain=domain.astype(int),
    )
    assert ours["estimate"] == pytest.approx(theirs.point_est[1])
    assert ours["se"] == pytest.approx(theirs.stderror[1])


def test_regression_matches_samplics_without_a_domain(people: pd.DataFrame) -> None:
    x = people[["group", "age"]].assign(intercept=1.0)
    ours = fit_linear(people, people["y"], x, pd.Series(True, index=people.index))
    theirs = SurveyGLM(ModelType.LINEAR)
    theirs.estimate(
        y=people["y"],
        x=x,
        samp_weight=people["weight"],
        stratum=people["stratum"],
        psu=people["psu"],
    )
    assert ours.coef.to_numpy() == pytest.approx(theirs.beta["point_est"])
    ses = np.sqrt(np.diag(ours.cov))
    assert ses == pytest.approx(theirs.beta["stderror"])


def test_dropping_people_first_gives_a_different_error(people: pd.DataFrame) -> None:
    """The reason for the domain argument: a PSU with nobody in the group still counts."""
    domain = ~((people["stratum"] == 1) & (people["psu"] == 1))
    kept = people[domain]
    right = mean(people, people["y"], domain)
    wrong = mean(kept, kept["y"], pd.Series(True, index=kept.index))
    assert right["estimate"] == pytest.approx(wrong["estimate"])
    assert right["se"] != pytest.approx(wrong["se"])


def test_missing_values_in_the_domain_are_refused(people: pd.DataFrame) -> None:
    people.loc[0, "y"] = np.nan
    x = pd.DataFrame({"intercept": 1.0}, index=people.index)
    with pytest.raises(ValueError, match="missing values"):
        fit_linear(people, people["y"], x, pd.Series(True, index=people.index))


def test_dummies_keep_missing_as_missing() -> None:
    column = pd.Series(["a", "b", None], name="edu")
    result = dummies(column, "a")
    assert list(result.columns) == ["edu=b"]
    assert result["edu=b"].tolist()[:2] == [0.0, 1.0]
    assert result["edu=b"].isna().tolist() == [False, False, True]
