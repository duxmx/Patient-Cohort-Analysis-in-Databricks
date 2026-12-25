"""The web page must match the saved results."""

from cohort.site import ROOT, build, questions


def test_page_is_up_to_date() -> None:
    saved = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    assert saved == build(), "run: python -m cohort.site"


def test_every_question_has_both_versions() -> None:
    asked = questions()
    assert len(asked) == 20
    assert all({"a", "b"} <= question.keys() for question in asked)
