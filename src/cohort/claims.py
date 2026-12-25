"""Build the synthetic lupus cohort without Databricks and save the counts.

Usage: python -m cohort.claims data/synpuf/csv results docs/figures

SYNTHETIC DATA: CMS DE-SynPUF sample 1. The counts test a method. They say nothing about
real patients.
"""

import csv
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import TYPE_CHECKING

import pandas as pd

from cohort.sql import read_sql

if TYPE_CHECKING:
    import duckdb  # Not installed in Databricks, which imports this module too.

ROOT = Path(__file__).parents[2]
FILES_CSV = ROOT / "codelists" / "claims_files.csv"
NDC_CSV = ROOT / "codelists" / "antimalarial_ndcs.csv"
CLAIMS_FILES = [
    "06_claims/01_lupus_claims.sql",
    "06_claims/02_people.sql",
    "06_claims/03_counts.sql",
]


def claims_files() -> list[tuple[str, str, int]]:
    """List each raw table, its CMS file and the row count in CMS's user manual."""
    with FILES_CSV.open(encoding="utf-8", newline="") as handle:
        return [(r["table"], r["file"], int(r["cms_rows"])) for r in csv.DictReader(handle)]


def download(raw: Path) -> None:
    """Fetch and unpack the CMS files that are not in the folder yet (372 MB, 3 GB unpacked)."""
    with FILES_CSV.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        if (raw / row["file"]).exists():
            continue
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / "file.zip"
            urllib.request.urlretrieve(row["url"], archive)
            partial = raw / f"{row['file']}.part"
            with (
                zipfile.ZipFile(archive) as files,
                files.open(row["file"]) as source,
                partial.open("wb") as target,
            ):
                shutil.copyfileobj(source, target, 1 << 24)
            partial.rename(raw / row["file"])
        print("downloaded", row["file"])


def connect() -> "duckdb.DuckDBPyConnection":
    """Open an empty database with the same schema names as Databricks."""
    import duckdb

    con = duckdb.connect()
    con.execute("ATTACH ':memory:' AS workspace")
    for schema in ("raw", "clean", "analysis"):
        con.execute(f"CREATE SCHEMA workspace.synpuf_{schema}")
    return con


def run(con: "duckdb.DuckDBPyConnection") -> None:
    for name in CLAIMS_FILES:
        con.execute(read_sql(ROOT / "sql" / name))


def check_claims(people: pd.DataFrame, counts: pd.DataFrame) -> list[str]:
    """Return the problems found in the finished tables."""
    a, b, c = (people[f"definition_{letter}"] for letter in "abc")
    size = counts.set_index(["part", "item"])["people"]
    problems = {
        "a person appears twice": people["person_id"].duplicated().any(),
        "a value is missing": people.isna().any().any(),
        "someone in B or C is not in A": ((b | c) & ~a).any(),
        "B is larger than B without the gap": (b & ~people["definition_b_no_gap"]).any(),
        "C is larger than C without the drug": (c & ~people["definition_c_no_drug"]).any(),
        "the overlap does not add up to A": size["overlap"].sum() != a.sum(),
    }
    return [name for name, found in problems.items() if found]


def figure(counts: pd.DataFrame, path: Path) -> None:
    """Draw the number of people under each definition."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from cohort.figures import BLUE, INK, SOFT_INK

    labels = {
        "A, broad": "A, broad: the code at least once",
        "B, common": "B, common: one inpatient claim, or\noutpatient claims 30 days apart",
        "C, strict": "C, strict: three dates and\nan antimalarial prescription",
    }
    rows = counts[counts["part"] == "definition"]
    fig, axes = plt.subplots(figsize=(9, 3.6), dpi=160)
    bars = axes.barh([labels[item] for item in rows["item"]], rows["people"], 0.5, color=BLUE)
    axes.bar_label(bars, [f"{n:,}" for n in rows["people"]], padding=6, color=INK, fontsize=11)
    axes.invert_yaxis()
    axes.set_xlim(0, rows["people"].max() * 1.12)
    axes.set_xticks([])
    axes.tick_params(length=0, labelcolor=INK, labelsize=10)
    axes.spines[:].set_visible(False)
    title = "SYNTHETIC DATA: the definition decides how many people have lupus"
    fig.text(0.02, 0.95, title, va="top", fontsize=13, weight="bold", color=INK)
    subtitle = "People counted in CMS's made-up Medicare claims, 2008\N{EN DASH}2010, sample 1"
    fig.text(0.02, 0.86, subtitle, va="top", fontsize=10, color=SOFT_INK)
    fig.subplots_adjust(left=0.34, right=0.98, top=0.76, bottom=0.04)
    fig.savefig(path, metadata={"Software": None})
    plt.close(fig)


def main(raw: Path, results: Path, figures: Path) -> None:
    raw.mkdir(parents=True, exist_ok=True)
    download(raw)
    con = connect()
    for table, file, cms_rows in claims_files():
        source = f"read_csv('{(raw / file).as_posix()}', all_varchar = true, header = true)"
        con.execute(f"CREATE VIEW workspace.synpuf_raw.{table} AS FROM {source}")
        rows = con.execute(f"SELECT COUNT(*) FROM workspace.synpuf_raw.{table}").fetchall()[0][0]
        if rows != cms_rows:
            raise ValueError(f"{file}: {rows} rows, CMS lists {cms_rows}")
    con.execute(
        "CREATE TABLE workspace.synpuf_raw.antimalarial_ndcs AS "
        f"FROM read_csv('{NDC_CSV.as_posix()}', all_varchar = true, header = true)"
    )
    run(con)
    undated = "SELECT COUNT(*) FROM workspace.synpuf_clean.lupus_claims WHERE claim_date IS NULL"
    if con.execute(undated).fetchall()[0][0]:
        raise ValueError("a lupus claim has no date, so the definitions cannot use it")
    people = con.execute("FROM workspace.synpuf_analysis.people").df()
    counts = con.execute("FROM workspace.synpuf_analysis.counts ORDER BY line").df()
    if problems := check_claims(people, counts):
        raise ValueError("\n".join(problems))
    out = results / "synthetic_claims.csv"
    counts.to_csv(out, index=False, lineterminator="\n")
    figure(counts, figures / "synthetic_claims.png")
    print(counts.to_string(index=False))


if __name__ == "__main__":
    main(*(Path(argument) for argument in sys.argv[1:4]))
