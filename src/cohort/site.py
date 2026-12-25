"""Build the public web page from the saved results.

Usage: python -m cohort.site

Every result on the page comes from results/ or docs/ai-test.md, so the page cannot
disagree with them. A test rebuilds it and compares.
"""

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parents[2]


def rows(text: str, heading: str) -> list[list[str]]:
    """Read the first Markdown table after a heading, without its header."""
    lines = text.split(f"\n{heading}\n", 1)[1].splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("|"))
    table = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        table.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return table


def questions() -> list[dict]:
    """Combine each test question with what Genie said in both versions."""
    text = (ROOT / "docs" / "ai-test.md").read_text(encoding="utf-8")
    found = {
        int(number): {"n": int(number), "text": question, "answer": answer}
        for number, _, question, answer, _ in rows(text, "## Test questions")
    }
    for number, version, _, said, right, mistake in rows(text, "## Results"):
        found[int(number)][version.lower()] = {
            "said": said,
            "right": right.startswith("Yes"),
            "mistake": mistake,
        }
    return list(found.values())


def build() -> str:
    """Fill in the template."""
    results = ROOT / "results"
    models = pd.read_csv(results / "table_2.csv").query("outcome == 'digit_symbol'")
    steps = [
        {"gap": round(-m.estimate, 2), "low": round(-m.high, 2), "high": round(-m.low, 2)}
        for m in models.itertuples()
    ]
    people = pd.read_csv(results / "attrition.csv").set_index("step")["people_left"]
    claims = pd.read_csv(results / "synthetic_claims.csv").set_index(["part", "item"])["people"]
    table_1 = pd.read_csv(results / "table_1.csv").set_index(["group", "row"])["estimate"]
    table_4 = pd.read_csv(results / "table_4.csv").set_index(["group", "row"])["estimate"]
    explorer = pd.read_csv(results / "explorer.csv")
    values = ["people_about", "with_diabetes", "without_diabetes", "points_lower", "low", "high"]
    groups = {
        "|".join(row[:3]): [round(v, 1) for v in row[3:9]] if row[9] else None
        for row in explorer[["age_group", "sex", "education", *values, "enough_people"]].itertuples(
            index=False, name=None
        )
    }
    asked = questions()
    data = {
        "steps": steps,
        "people": [
            {"n": int(people[2]), "label": "had the survey's health exam"},
            {"n": int(people[3]), "label": "were 60 or over"},
            {"n": int(people[5]), "label": "took the test and had a known diabetes status"},
            {"n": int(people[6]), "label": "had all the information needed to compare"},
        ],
        "choices": {
            column: list(explorer[column].unique()) for column in ("age_group", "sex", "education")
        },
        "groups": groups,
        "questions": asked,
        "definitions": [int(n) for n in claims["definition"]],
    }
    words = {
        "gap": f"{steps[0]['gap']:.1f}",
        "gap_main": f"{steps[2]['gap']:.1f}",
        "cohort": f"{people[5]:,}",
        "models": f"{people[6]:,}",
        "score_yes": f"{table_1['Diabetes', 'digit_symbol, mean']:.0f}",
        "score_no": f"{table_1['No diabetes', 'digit_symbol, mean']:.0f}",
        "stroke_in": f"{table_4['In the models', 'stroke, %']:.0f}",
        "stroke_out": f"{table_4['Left out', 'stroke, %']:.0f}",
        "questions": str(len(asked)),
        "right_a": str(sum(q["a"]["right"] for q in asked)),
        "right_b": str(sum(q["b"]["right"] for q in asked)),
        "def_a": f"{claims['definition', 'A, broad']:,}",
        "one_date": f"{claims['data check', 'In A with the code on one date only']:,}",
    }
    page = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
    page = re.sub(r"\{\{(\w+)\}\}", lambda match: words[match[1]], page)
    # Escaping "<" keeps any text in the data from closing the script.
    return page.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))


def main() -> None:
    path = ROOT / "site" / "index.html"
    path.write_text(build(), encoding="utf-8", newline="\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
