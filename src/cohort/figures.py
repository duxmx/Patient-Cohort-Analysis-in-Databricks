"""Draw the report figures from the saved result tables.

Usage: python -m cohort.figures results docs/figures
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from cohort.models import MAIN_MODEL

INK, SOFT_INK, GRID, AXIS, BLUE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0"
MODEL_LABELS = {
    "1. No adjustment": "1. No adjustment",
    "2. Age, sex, race and Hispanic origin": "2. Age, sex, race and Hispanic origin",
    "3. Plus education (main)": "3. Plus education (main model)",
    "4. Plus smoking and conditions": "4. Plus smoking, blood pressure,\nheart disease and stroke",
}
CHECK_LABELS = {
    "1. Doctor's diagnosis alone": "Diabetes by doctor's diagnosis alone",
    '2. Without untested "no" answers': 'Without people who said "no"\nand had no HbA1c test',
    "3. Everyone available": "Everyone with the Model 3 covariates",
    "4. Income": "Only people with an income value",
}


def estimates(rows: pd.DataFrame, title: str, subtitle: str, path: Path) -> None:
    """Draw one dot and 95% interval per row, in the order given."""
    height = 1.75 + 0.62 * len(rows)
    figure, axes = plt.subplots(figsize=(9, height), dpi=160)
    positions = range(len(rows) - 1, -1, -1)
    axes.hlines(positions, rows["low"], rows["high"], color=BLUE, linewidth=2)
    axes.plot(rows["estimate"], positions, "o", color=BLUE, markersize=9)
    for y, row in zip(positions, rows.itertuples(), strict=True):
        text = f"{row.estimate:.1f} ({row.low:.1f} to {row.high:.1f})".replace(
            "-", "\N{MINUS SIGN}"
        )
        axes.text(0.35, y, text, va="center", color=INK, fontsize=10)
    axes.axvline(0, color=AXIS, linewidth=1)
    axes.set_xlim(-12, 3.6)
    axes.set_xticks(range(-12, 1, 2))
    axes.set_ylim(-0.6, len(rows) - 0.4)
    axes.set_yticks(list(positions), rows["label"], color=INK, fontsize=10)
    axes.grid(axis="x", color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.tick_params(length=0, colors=SOFT_INK)
    axes.tick_params(axis="y", labelcolor=INK)
    axes.spines[:].set_visible(False)
    axes.set_xlabel(
        "Difference in Digit Symbol score, diabetes minus no diabetes (points)", color=SOFT_INK
    )
    figure.text(0.02, 1 - 0.18 / height, title, va="top", fontsize=13, weight="bold", color=INK)
    figure.text(0.02, 1 - 0.50 / height, subtitle, va="top", fontsize=10, color=SOFT_INK)
    figure.subplots_adjust(left=0.34, right=0.98, top=1 - 0.95 / height, bottom=0.62 / height)
    figure.savefig(path, metadata={"Software": None})
    plt.close(figure)


def main(results: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    models = pd.read_csv(results / "table_2.csv")
    checks = pd.read_csv(results / "table_3.csv")

    rows = models[models["outcome"] == "digit_symbol"]
    estimates(
        rows.assign(label=rows["model"].map(MODEL_LABELS)),
        "The gap shrinks after adjustment but does not disappear",
        f"U.S. adults aged 60 and over, NHANES 2011\N{EN DASH}2014, {rows['n'].iloc[0]:,} people. "
        "Lines are 95% confidence intervals.",
        out / "models.png",
    )

    main_row = rows[rows["model"] == MAIN_MODEL].assign(label="Main result (Model 3)")
    same_model = checks[checks["model"] == MAIN_MODEL]
    same_model = same_model.assign(label=same_model["check"].map(CHECK_LABELS))
    with_income = checks[checks["model"].str.endswith("plus income ratio")].assign(
        label="Same people, adjusting for income too"
    )
    estimates(
        pd.concat([main_row, same_model, with_income]),
        "The main result barely moves when the choices change",
        "Model 3: age, sex, race and Hispanic origin, and education. "
        "Lines are 95% confidence intervals.",
        out / "sensitivity.png",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
