"""Every column Genie can see has a description."""

from pathlib import Path

from cohort.describe import comment_statements, descriptions

ROOT = Path(__file__).parents[1]
DICTIONARY = ROOT / "docs" / "data-dictionary.md"


def test_dictionary_matches_the_table_columns() -> None:
    sql = (ROOT / "sql" / "03_cohort" / "01_people.sql").read_text(encoding="utf-8")
    final_select = sql.rsplit("SELECT", 1)[1].split("FROM")[0]
    columns = [line.split()[-1].strip(",") for line in final_select.strip().splitlines()]
    assert list(descriptions(DICTIONARY)) == columns


def test_apostrophes_are_escaped() -> None:
    for statement in comment_statements(DICTIONARY):
        text = statement.split(" COMMENT ", 1)[1]
        assert "'" not in text[1:-1].replace("\\'", "")
