"""The commit hook must refuse AI attribution and allow ordinary messages."""

import shutil
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).parents[1] / ".githooks" / "commit-msg"


@pytest.mark.skipif(shutil.which("sh") is None, reason="needs a POSIX shell")
@pytest.mark.parametrize(
    ("message", "allowed"),
    [
        ("feat: add a table", True),
        ("docs: explain how AI was used", True),
        ("feat: x\n\nCo-Authored-By: Some Tool <noreply@example.com>", False),
        ("feat: x\n\nGenerated with [Some Tool](https://example.com)", False),
        ("feat: x\n\n\U0001f916 Generated with [Some Tool](https://example.com)", False),
    ],
)
def test_commit_hook(tmp_path: Path, message: str, allowed: bool) -> None:
    path = tmp_path / "message.txt"
    path.write_text(message + "\n", encoding="utf-8")
    result = subprocess.run(["sh", HOOK.as_posix(), path.as_posix()], capture_output=True)
    assert (result.returncode == 0) is allowed
