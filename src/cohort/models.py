"""The models and tables fixed in docs/study-plan.md."""

import pandas as pd

from cohort.survey import dummies, fit_linear, mean

OUTCOMES = {
    "digit_symbol": "Digit Symbol (main)",
    "delayed_recall": "CERAD delayed recall (secondary)",
    "animal_fluency": "Animal Fluency (secondary)",
}
# Reference groups for the categories. The choice does not affect the diabetes estimate.
REFERENCES = {
    "sex": "male",
    "race": "Non-Hispanic White",
    "education": "3 High school or GED",
    "smoking": "never",
}
MODELS = {
    "1. No adjustment": [],
    "2. Age, sex, race and Hispanic origin": ["age", "sex", "race"],
    "3. Plus education (main)": ["age", "sex", "race", "education"],
    "4. Plus smoking and conditions": [
        "age",
        "sex",
        "race",
        "education",
        "smoking",
        "high_blood_pressure",
        "heart_disease",
        "stroke",
    ],
}
ALL_COVARIATES = MODELS["4. Plus smoking and conditions"]
SMALLEST_GROUP = 10


def covariate_columns(people: pd.DataFrame, names: list[str]) -> pd.DataFrame:
    """Turn the named covariates into numeric model columns."""
    parts = []
    for name in names:
        if name == "age":
            # Centered at 70 so that age and its square are not nearly identical.
            age = people["age"].astype(float) - 70
            parts.append(pd.DataFrame({"age": age, "age_squared": age**2}))
        elif name in REFERENCES:
            parts.append(dummies(people[name], REFERENCES[name]))
        else:
            parts.append(people[[name]].astype(float))
    return pd.concat(parts, axis=1) if parts else pd.DataFrame(index=people.index)


def complete(people: pd.DataFrame) -> pd.Series:
    """Cohort members with every Model 4 covariate. All four models use these people."""
    return people["in_cohort"].astype(bool) & people[ALL_COVARIATES].notna().all(axis=1)


def difference(
    people: pd.DataFrame, outcome: str, covariates: list[str], exposure: str = "diabetes"
) -> dict[str, float]:
    """Difference in mean score between people with and without the exposure."""
    group = people[exposure].astype(float)
    domain = complete(people) & people[outcome].notna() & group.notna()
    x = covariate_columns(people, covariates).assign(exposure=group, intercept=1.0)
    # Drop categories with nobody in the domain, which cannot be estimated.
    x = x.loc[:, (x[domain] != 0).any()]
    return fit_linear(people, people[outcome].astype(float), x, domain).term("exposure")


def run_models(people: pd.DataFrame) -> pd.DataFrame:
    """Every planned estimate: three outcomes, four models, and the sensitivity check."""
    runs = [(outcome, "diabetes") for outcome in OUTCOMES]
    runs.append(("digit_symbol", "diabetes_diagnosed"))
    return pd.DataFrame(
        {"outcome": outcome, "exposure": exposure, "model": model}
        | difference(people, outcome, covariates, exposure)
        for outcome, exposure in runs
        for model, covariates in MODELS.items()
    )


def describe(people: pd.DataFrame, groups: dict[str, pd.Series]) -> pd.DataFrame:
    """Weighted means and percentages for each group, hiding cells with few people."""
    numeric = ["age", "hba1c", *OUTCOMES]
    yes_no = ["high_blood_pressure", "heart_disease", "stroke"]
    rows = []
    for group, inside in groups.items():
        rows.append({"group": group, "row": "people", "n": int(inside.sum())})
        for column in numeric:
            values = people[column].astype(float)
            rows.append(_cell(people, group, f"{column}, mean", values, inside, 1))
        for column in yes_no:
            rows.append(
                _cell(people, group, f"{column}, %", people[column].astype(float), inside, 100)
            )
        for column in REFERENCES:
            for level in sorted(people.loc[inside, column].dropna().unique()):
                share = (people[column] == level).astype(float).where(people[column].notna())
                rows.append(_cell(people, group, f"{column}: {level}, %", share, inside, 100))
    return pd.DataFrame(rows)


def _cell(
    people: pd.DataFrame,
    group: str,
    row: str,
    values: pd.Series,
    inside: pd.Series,
    scale: int,
) -> dict[str, object]:
    known = values[inside & values.notna()]
    count = int(known.sum()) if scale == 100 else len(known)
    if min(count, len(known) - count if scale == 100 else count) < SMALLEST_GROUP:
        return {"group": group, "row": row, "n": None, "estimate": None, "se": None}
    result = mean(people, values, inside)
    return {
        "group": group,
        "row": row,
        "n": count,
        "estimate": scale * result["estimate"],
        "se": scale * result["se"],
    }
