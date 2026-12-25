# Notes for the coding agent

## Commands

```sh
ruff check . && ruff format --check .
sqlfluff lint sql
pytest
```

Run all three before saying a change works, and show the output.

## Working rules

- Plan, then code, then check. One milestone per branch and pull request; the author reviews and merges.
- **The author reviews the cohort SQL** (`sql/02_clean`, `sql/03_cohort`) line by line. The agent writes it, checks it against a separate build, and explains it: joins, dropped rows, weights, codes counted as values.
- Small commits, Conventional Commits style, with the reason in the body when it is not obvious. Never rewrite history. No AI attribution lines; `.githooks/commit-msg` refuses them.
- Do not weaken a test to make it pass.
- Numbers in documents come from a query in this repository, never from memory.
- No secrets, tokens or raw data in git.
- Do not touch anything outside this repository and its Databricks schemas without asking.
- Record real agent mistakes in `docs/ai-log.md`.

## Study rules

- People in NHANES are **participants** or **adults**, never "patients". NHANES is a survey with an examination, not medical records or claims.
- Say "associated with", never "causes". A test score is not a diagnosis.
- Check every variable and code against the CDC codebook for that file **and cycle**.
- Exam weight is `WTMEC2YR / 2` for the two cycles combined. Standard errors use `SDMVSTRA` and `SDMVPSU`.
- Keep everyone who was examined in the design and mark the study group. Never drop people first.
- Refused and don't know (7, 9, 77, 99) are missing, not values. Age is top-coded at 80.
- Follow `docs/study-plan.md`. Label anything decided after seeing results as "decided after seeing results".
- Do not publish tables with very small groups or try to identify anyone.
