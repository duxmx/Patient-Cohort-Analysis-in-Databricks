"""Read the CDC NHANES transport files without changing their values."""

import csv
import hashlib
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

RAW_FILES_CSV = Path(__file__).parents[2] / "codelists" / "raw_files.csv"
BASE_URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public"

# pandas decodes a stored zero in an XPORT file as about 5.4e-79. No NHANES
# value is anywhere near this small, so anything below it is a true zero.
_ZERO_LIMIT = 1e-70


@dataclass(frozen=True)
class RawFile:
    """One published NHANES file and the row count in its CDC codebook."""

    name: str
    cycle: str
    cdc_rows: int

    @property
    def url(self) -> str:
        first_year = self.cycle.split("-")[0]
        return f"{BASE_URL}/{first_year}/DataFiles/{self.name}.XPT"


def raw_files(path: Path = RAW_FILES_CSV) -> list[RawFile]:
    """List the files this project uses."""
    with path.open(encoding="utf-8", newline="") as handle:
        return [
            RawFile(row["file"], row["cycle"], int(row["cdc_rows"]))
            for row in csv.DictReader(handle)
        ]


def restore_zeros(frame: pd.DataFrame) -> pd.DataFrame:
    """Turn the tiny numbers pandas returns for stored zeros back into 0."""
    numeric = frame.select_dtypes("number").columns
    result = frame.copy()
    result[numeric] = frame[numeric].mask(frame[numeric].abs() < _ZERO_LIMIT, 0.0)
    return result


def read_xpt(path: Path) -> pd.DataFrame:
    """Read one NHANES transport file. SEQN becomes a whole number."""
    frame = restore_zeros(pd.read_sas(path, format="xport", encoding="ISO-8859-1"))
    return frame.astype({"SEQN": "int64"})


def check(frame: pd.DataFrame, raw_file: RawFile) -> None:
    """Fail if the file does not match CDC's row count or repeats a person."""
    if len(frame) != raw_file.cdc_rows:
        raise ValueError(f"{raw_file.name}: {len(frame)} rows, CDC lists {raw_file.cdc_rows}")
    if frame["SEQN"].duplicated().any():
        raise ValueError(f"{raw_file.name}: SEQN is not unique")


def sha256(path: Path) -> str:
    """Checksum of a file, used to prove which version was analyzed."""
    return hashlib.sha256(path.read_bytes()).hexdigest()
