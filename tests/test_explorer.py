"""The explorer must agree with the main analysis and hide small groups."""

import pandas as pd

from cohort.explorer import FEWEST, explore
from cohort.models import complete, difference


def test_everyone_matches_the_unadjusted_model(people: pd.DataFrame) -> None:
    table = explore(people)
    everyone = table.query("age_group == 'All' and sex == 'All' and education == 'All'").iloc[0]
    main = difference(people, "digit_symbol", [])
    assert len(table) == 48
    assert everyone["points_lower"] == -main["estimate"]
    assert (everyone["low"], everyone["high"]) == (-main["high"], -main["low"])


def test_small_groups_are_hidden_and_counts_are_rounded(people: pd.DataFrame) -> None:
    group = complete(people) & people["age"].eq(80) & people["sex"].eq("male")
    drop = people.index[group & people["diabetes"]][FEWEST - 1 :]
    table = explore(people.assign(in_cohort=people["in_cohort"] & ~people.index.isin(drop)))
    hidden = table.query("age_group == '80 and over' and sex == 'Men' and education == 'All'")
    assert not hidden["enough_people"].item()
    assert hidden[["people_about", "with_diabetes", "points_lower", "low"]].isna().all(axis=None)
    assert (table["people_about"].dropna() % 10 == 0).all()
