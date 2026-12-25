"""Print the provenance table for docs/data-sources.md from the files on disk.

Usage: python -m cohort.sources data/raw
"""

import sys
from datetime import date
from pathlib import Path

from cohort.nhanes import check, raw_files, read_xpt, sha256


def table(folder: Path) -> str:
    """Build the table, checking each file on the way."""
    lines = [
        "| File | Rows | Bytes | Downloaded | SHA-256 |",
        "|---|---:|---:|---|---|",
    ]
    for raw_file in raw_files():
        path = folder / f"{raw_file.name}.XPT"
        frame = read_xpt(path)
        check(frame, raw_file)
        stat = path.stat()
        downloaded = date.fromtimestamp(stat.st_mtime).isoformat()
        lines.append(
            f"| [{raw_file.name}]({raw_file.url}) | {len(frame):,} | {stat.st_size:,} "
            f"| {downloaded} | `{sha256(path)}` |"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    print(table(Path(sys.argv[1])))
