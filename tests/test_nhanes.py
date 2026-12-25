import pandas as pd
import pytest

from cohort.nhanes import RawFile, check, raw_files, restore_zeros


def test_raw_file_list_is_complete() -> None:
    files = raw_files()
    assert len(files) == 14
    assert len({f.name for f in files}) == 14
    assert files[1].url.endswith("/2013/DataFiles/DEMO_H.XPT")


def test_restore_zeros_changes_only_zeros() -> None:
    frame = pd.DataFrame({"x": [5.397605346934028e-79, 0.5, None], "t": ["a", "b", "c"]})
    result = restore_zeros(frame)
    assert result["x"].tolist()[:2] == [0.0, 0.5]
    assert result["x"].isna().tolist() == [False, False, True]
    assert result["t"].tolist() == ["a", "b", "c"]


def test_check_refuses_wrong_count_and_repeated_people() -> None:
    raw_file = RawFile("DEMO_G", "2011-2012", 2)
    check(pd.DataFrame({"SEQN": [1, 2]}), raw_file)
    with pytest.raises(ValueError, match="CDC lists 2"):
        check(pd.DataFrame({"SEQN": [1]}), raw_file)
    with pytest.raises(ValueError, match="not unique"):
        check(pd.DataFrame({"SEQN": [1, 1]}), raw_file)
