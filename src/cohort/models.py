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
MAIN_MODEL = "3. Plus education (main)"
INCOME = "income_ratio"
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


def complete(people: pd.DataFrame, covariates: list[str] = ALL_COVARIATES) -> pd.Series:
    """Cohort members with every named covariate. By default, the people in the models."""
    return people["in_cohort"].astype(bool) & people[covariates].notna().all(axis=1)


def untested_no(people: pd.DataFrame) -> pd.Series:
    """Cohort members whose doctor's answer is no and whose HbA1c is missing."""
    said_no = people["diabetes_diagnosed"].eq(False) & people["diabetes"].eq(False)
    return people["in_cohort"].astype(bool) & said_no & people["hba1c"].isna()


def difference(
    people: pd.DataFrame,
    outcome: str,
    covariates: list[str],
    exposure: str = "diabetes",
    among: pd.Series | None = None,
) -> dict[str, float]:
    """Difference in mean score between people with and without the exposure.

    ``among`` is the group to study, by default the people in the models.
    """
    group = people[exposure].astype(float)
    among = complete(people) if among is None else among
    domain = among & people[outcome].notna() & group.notna()
    x = covariate_columns(people, covariates).assign(exposure=group, intercept=1.0)
    # Drop categories with nobody in the domain, which cannot be estimated.
    x = x.loc[:, (x[domain] != 0).any()]
    return fit_linear(people, people[outcome].astype(float), x, domain).term("exposure")


def run_models(people: pd.DataFrame) -> pd.DataFrame:
    """The four models for all three outcomes (Table 2)."""
    return pd.DataFrame(
        {"outcome": outcome, "model": model} | difference(people, outcome, covariates)
        for outcome in OUTCOMES
        for model, covariates in MODELS.items()
    )


def run_sensitivity(people: pd.DataFrame) -> pd.DataFrame:
    """The four sensitivity checks on the main outcome (Table 3)."""
    outcome = "digit_symbol"
    main = MODELS[MAIN_MODEL]
    tested = complete(people) & ~untested_no(people)
    has_income = complete(people, [*ALL_COVARIATES, INCOME])
    rows = []

    def add(check: str, model: str, result: dict[str, float]) -> None:
        rows.append({"check": check, "model": model} | result)

    for model, covariates in MODELS.items():
        result = difference(people, outcome, covariates, exposure="diabetes_diagnosed")
        add("1. Doctor's diagnosis alone", model, result)
    for model, covariates in MODELS.items():
        result = difference(people, outcome, covariates, among=tested)
        add('2. Without untested "no" answers', model, result)
    for model, covariates in list(MODELS.items())[:3]:
        available = complete(people, covariates)
        result = difference(people, outcome, covariates, among=available)
        add("3. Everyone available", model, result)
    add("4. Income", MAIN_MODEL, difference(people, outcome, main, among=has_income))
    result = difference(people, outcome, [*main, INCOME], among=has_income)
    add("4. Income", f"{MAIN_MODEL}, plus income ratio", result)
    return pd.DataFrame(rows)


def count_choices(people: pd.DataFrame) -> pd.DataFrame:
    """How many people each choice in the study plan affects (Table 5)."""
    cohort = people["in_cohort"].astype(bool)
    used = complete(people)
    no_income = people[INCOME].isna()
    groups = {
        "In the cohort": cohort,
        "Doctor's answer is no, HbA1c missing": untested_no(people),
        "Missing a Model 4 covariate, so not in the models": cohort & ~used,
        "In the models": used,
        "In the cohort, no income value": cohort & no_income,
        "In the models, no income value": used & no_income,
    }
    return pd.DataFrame({"group": g, "people": int(inside.sum())} for g, inside in groups.items())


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


def all_tables(people: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Tables 1 to 5, numbered as in the study plan."""
    cohort = people["in_cohort"].astype(bool)
    diabetes = people["diabetes"].eq(True)
    older = people["age"] >= 60
    used = complete(people)
    return {
        "table_1": describe(
            people, {"Diabetes": cohort & diabetes, "No diabetes": cohort & ~diabetes}
        ),
        "table_2": run_models(people),
        "table_3": run_sensitivity(people),
        "table_4": describe(people, {"In the models": used, "Left out": older & ~used}),
        "table_5": count_choices(people),
    }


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
