# Patient Cohort Analysis in Databricks

Health data can answer important questions, but only if the right people are counted in the right way. This project builds a cohort from public CDC data and asks two questions:

1. **Is diabetes associated with lower cognitive test scores in U.S. adults aged 60 and over,** and how much of the difference remains after accounting for age, education and other factors?
2. **Can an AI tool answer questions about this cohort correctly?** Databricks Genie is asked questions with known answers, before and after its data is documented, and its mistakes are recorded.

The data is from NHANES 2011–2014, a national health survey with physical exams. It is real and de-identified, but it is not medical records or insurance claims. Each person was measured once. The results show associations, not causes.

**Status:** in progress.

## Repository layout

| Folder | Contents |
|---|---|
| `sql/` | Queries in run order: raw, clean, cohort, analysis |
| `src/cohort/` | Shared Python, with tests in `tests/` |
| `notebooks/` | Thin Databricks notebooks, in run order |
| `codelists/` | Survey codes and their meanings, as CSV |
| `docs/` | Study plan, data sources, data dictionary, AI test and AI log |

## Development

Python 3.11 or later.

```sh
python -m venv .venv
.venv/Scripts/activate        # Windows; on macOS or Linux: source .venv/bin/activate
pip install -e ".[dev]"
git config core.hooksPath .githooks
ruff check . && ruff format --check . && sqlfluff lint sql && pytest
```

## How AI was used

A coding agent (Claude Code) wrote most of the SQL, Python, tests and documentation, working from the author's design and decisions. The author reviews every change before it is merged. Its mistakes are recorded in [docs/ai-log.md](docs/ai-log.md).

## Data and license

The code is under the [MIT License](LICENSE). NHANES data is published by the CDC's National Center for Health Statistics under its own terms and is not stored in this repository. This project uses public, de-identified data and is not medical advice.
