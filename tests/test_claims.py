"""Run the claims SQL on made-up people, one for each rule in the claims plan."""

import subprocess
import sys

import pandas as pd
import pytest

from cohort.claims import check_claims, connect, run

HYDROXYCHLOROQUINE = "00024156210"
DIAGNOSES = {"inpatient": 10, "outpatient": 10, "carrier_a": 8, "carrier_b": 8}

Claim = tuple[str, str, str]  # table, date, column holding the lupus code


def build(claims: list[Claim], drug: str | None = None) -> pd.Series:
    """Build the analysis table for one person, with a second person who has no claims."""
    con = connect()
    for table, number in DIAGNOSES.items():
        columns = ["DESYNPUF_ID", "CLM_ID", "CLM_FROM_DT"]
        columns += [f"ICD9_DGNS_CD_{i}" for i in range(1, number + 1)]
        if table in ("inpatient", "outpatient"):
            columns.append("ADMTNG_ICD9_DGNS_CD")
        if table.startswith("carrier"):
            columns += [f"LINE_ICD9_DGNS_CD_{i}" for i in range(1, 14)]
        rows = [
            {"DESYNPUF_ID": "p", "CLM_ID": str(i), "CLM_FROM_DT": date, column: "7100"}
            for i, (name, date, column) in enumerate(claims)
            if name == table
        ]
        # A claim with a similar code, which must not count.
        rows.append({"DESYNPUF_ID": "p", "CLM_ID": "x", "CLM_FROM_DT": "20080101"})
        rows[-1]["ICD9_DGNS_CD_1"] = "7101"
        load(con, table, pd.DataFrame(rows, columns=columns))
    people = pd.DataFrame({"DESYNPUF_ID": ["p", "q"], "PLAN_CVRG_MOS_NUM": ["12", "0"]})
    load(con, "beneficiary_2008", people)
    load(con, "beneficiary_2009", people[:1])
    load(con, "beneficiary_2010", people[:0])
    fills = [{"DESYNPUF_ID": "p", "PROD_SRVC_ID": drug}] if drug else []
    load(con, "prescriptions", pd.DataFrame(fills, columns=["DESYNPUF_ID", "PROD_SRVC_ID"]))
    load(con, "antimalarial_ndcs", pd.DataFrame({"ndc": [HYDROXYCHLOROQUINE]}))
    run(con)
    table = con.execute("FROM workspace.synpuf_analysis.people ORDER BY person_id").df()
    counts = con.execute("FROM workspace.synpuf_analysis.counts").df()
    assert check_claims(table, counts) == []
    assert table["person_id"].tolist() == ["p", "q"]
    assert not table.loc[1, "definition_a"]
    return table.loc[0]


def load(con, table: str, frame: pd.DataFrame) -> None:  # noqa: ANN001
    con.register("frame", frame.astype("string"))
    con.execute(f"CREATE TABLE workspace.synpuf_raw.{table} AS FROM frame")
    con.unregister("frame")


FIRST = "ICD9_DGNS_CD_1"


@pytest.mark.parametrize(
    ("claims", "drug", "expected"),
    [
        ([], None, ""),
        ([("carrier_a", "20080101", FIRST)], None, "a"),
        ([("carrier_b", "20080101", "LINE_ICD9_DGNS_CD_13")], None, "a"),
        ([("outpatient", "20080101", "ICD9_DGNS_CD_10")], None, "a"),
        ([("inpatient", "20080101", "ICD9_DGNS_CD_10")], None, "ab"),
        ([("inpatient", "20080101", "ADMTNG_ICD9_DGNS_CD")], None, ""),
        ([("carrier_a", "20080101", FIRST), ("outpatient", "20080130", FIRST)], None, "a"),
        ([("carrier_a", "20080101", FIRST), ("outpatient", "20080131", FIRST)], None, "ab"),
        ([("carrier_a", f"2008010{day}", FIRST) for day in (1, 2, 3)], HYDROXYCHLOROQUINE, "ac"),
        ([("carrier_a", f"20080{month}01", FIRST) for month in (1, 2, 3)], None, "ab"),
        (
            [("carrier_a", f"20080{month}01", FIRST) for month in (1, 2, 3)],
            HYDROXYCHLOROQUINE,
            "abc",
        ),
        ([("carrier_a", f"20080{month}01", FIRST) for month in (1, 2, 3)], "00000000000", "ab"),
        ([("carrier_a", "20080101", FIRST)] * 3, HYDROXYCHLOROQUINE, "a"),
    ],
)
def test_definitions_follow_the_plan(claims: list[Claim], drug: str | None, expected: str) -> None:
    person = build(claims, drug)
    assert "".join(letter for letter in "abc" if person[f"definition_{letter}"]) == expected


@pytest.mark.parametrize("table", ["inpatient", "outpatient"])
def test_admitting_diagnosis_alone_is_reported_but_not_counted(table: str) -> None:
    person = build([(table, "20080101", "ADMTNG_ICD9_DGNS_CD")])
    assert not person["definition_a"]
    assert person["admitting_diagnosis_only"]


def test_drug_coverage_adds_up_the_years_present() -> None:
    assert build([])["drug_coverage_months"] == 24


def test_module_loads_without_duckdb() -> None:
    code = "import sys; sys.modules['duckdb'] = None; import cohort.claims"
    subprocess.run([sys.executable, "-c", code], check=True)
