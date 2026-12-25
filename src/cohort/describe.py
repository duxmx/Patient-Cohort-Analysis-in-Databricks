"""Turn the data dictionary into column descriptions for the analysis tables."""

import re
from pathlib import Path

PEOPLE = "workspace.nhanes_analysis.people"


def descriptions(dictionary: Path) -> dict[str, str]:
    """Read each column's description from the first table in the data dictionary."""
    text = dictionary.read_text(encoding="utf-8").split("\n## ")[0]
    found = {}
    for line in text.splitlines():
        if line.startswith("| `"):
            column, _, source, values, missing = (c.strip() for c in line.strip("|").split(" | "))
            text = f"{values}. NHANES source: {source}. Missing means: {missing}."
            found[column.strip("`")] = re.sub(r"[`*]", "", text).replace("..", ".")
    return found


def comment_statements(dictionary: Path) -> list[str]:
    """Write one statement per column."""
    statements = []
    for column, text in descriptions(dictionary).items():
        escaped = text.replace("'", "\\'")
        statements.append(f"ALTER TABLE {PEOPLE} ALTER COLUMN {column} COMMENT '{escaped}'")
    return statements
