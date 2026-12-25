import pandas as pd
import pytest

from cohort.checks import COLUMNS, check_attrition, check_people


@pytest.fixture
def people() -> pd.DataFrame:
    row = {
        "seqn": 1,
        "cycle": "2011-2012",
        "stratum": 90,
        "psu": 1,
        "weight": 1000.0,
        "age": 70,
        "sex": "female",
        "race": "Other Hispanic",
        "education": "3 High school or GED",
        "income_ratio": 5.0,
        "smoking": "never",
        "diabetes": True,
        "diabetes_diagnosed": True,
        "high_blood_pressure": False,
        "heart_disease": False,
        "stroke": None,
        "hba1c": 7.1,
        "digit_symbol": 0.0,
        "delayed_recall": 5.0,
        "animal_fluency": 15.0,
        "in_cohort": True,
        "exclusion_reason": None,
    }
    younger = row | {"seqn": 2, "age": 30, "in_cohort": False, "exclusion_reason": "under 60"}
    return pd.DataFrame([row, younger], columns=COLUMNS)


def test_a_good_table_passes(people: pd.DataFrame) -> None:
    assert check_people(people, examined=2) == []


@pytest.mark.parametrize(
    ("column", "value", "problem"),
    [
        ("seqn", 2, "more than once"),
        ("weight", 0.0, "weights"),
        ("stroke", 9, "stroke has values"),
        ("age", 59, "ages"),
        ("income_ratio", 9.0, "income_ratio is outside"),
        ("digit_symbol", None, "no Digit Symbol score"),
        ("digit_symbol", 999.0, "outside 0 to 133"),
        ("diabetes", None, "unknown diabetes"),
        ("exclusion_reason", "under 60", "has an exclusion reason"),
    ],
)
def test_a_bad_value_is_reported(
    people: pd.DataFrame, column: str, value: object, problem: str
) -> None:
    people[column] = people[column].astype(object)
    people.loc[0, column] = value
    assert any(problem in p for p in check_people(people, examined=2))


def test_attrition_must_add_up(people: pd.DataFrame) -> None:
    good = pd.DataFrame({"people_left": [5, 2, 1], "removed": [0, 3, 1]})
    assert check_attrition(good, people) == []
    bad = good.assign(removed=[0, 3, 0])
    assert check_attrition(bad, people) == ["attrition steps do not add up"]
