"""Made-up people shared by the tests."""

import numpy as np
import pandas as pd
import pytest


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
