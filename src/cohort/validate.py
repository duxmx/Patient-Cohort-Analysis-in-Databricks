"""Reproduce published CDC figures before trusting any other result.

Usage: python -m cohort.validate data/raw

Target: Brody and others (2019), National Health Statistics Reports 126, Tables 3 to 5.
It covers everyone aged 60 and over with a score, whatever their diabetes status.
"""

import sys
from pathlib import Path

import pandas as pd

from cohort.nhanes import read_xpt
from cohort.survey import mean

# (test, group, sample size, mean, standard error) as printed in the report.
PUBLISHED = [
    ("CFDDS", "all", 3014, 51.8, 0.6),
    ("CFDDS", "60-69", 1628, 57.1, 0.7),
    ("CFDDS", "70-79", 894, 47.9, 0.6),
    ("CFDDS", "80+", 492, 39.9, 0.7),
    ("CFDDS", "men", 1469, 50.0, 0.6),
    ("CFDDS", "women", 1545, 53.4, 0.6),
    ("CFDCSR", "all", 3126, 6.1, 0.1),
    ("CFDAST", "all", 3110, 17.9, 0.2),
]


def load(folder: Path) -> pd.DataFrame:
    """Everyone examined in 2011-2014, with cognitive scores where they exist."""
    cycles = [
        read_xpt(folder / f"DEMO_{c}.XPT").merge(
            read_xpt(folder / f"CFQ_{c}.XPT"), on="SEQN", how="left", validate="one_to_one"
        )
        for c in "GH"
    ]
    people = pd.concat(cycles, ignore_index=True)
    people = people[people["RIDSTATR"] == 2].reset_index(drop=True)
    return people.assign(
        stratum=people["SDMVSTRA"], psu=people["SDMVPSU"], weight=people["WTMEC2YR"] / 2
    )


def compare(people: pd.DataFrame) -> pd.DataFrame:
    """Compute each published figure and mark whether it agrees after rounding."""
    age, sex = people["RIDAGEYR"], people["RIAGENDR"]
    groups = {
        "all": age >= 60,
        "60-69": age.between(60, 69),
        "70-79": age.between(70, 79),
        "80+": age >= 80,
        "men": (age >= 60) & (sex == 1),
        "women": (age >= 60) & (sex == 2),
    }
    rows = []
    for test, group, n, published, published_se in PUBLISHED:
        ours = mean(people, people[test], groups[group])
        rows.append(
            {
                "test": test,
                "group": group,
                "n": ours["n"],
                "n_cdc": n,
                "mean": round(ours["estimate"], 3),
                "mean_cdc": published,
                "se": round(ours["se"], 3),
                "se_cdc": published_se,
                "agrees": ours["n"] == n
                and abs(ours["estimate"] - published) <= 0.0501
                and abs(ours["se"] - published_se) <= 0.0501,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    result = compare(load(Path(sys.argv[1])))
    print(result.to_string(index=False))
    sys.exit(0 if result["agrees"].all() else 1)
