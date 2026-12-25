# Patient Cohort Analysis in Databricks

Health data can answer important questions, but only if the right people are counted in the right way. This project builds a cohort from public CDC data and asks two questions:

1. **Is diabetes associated with lower cognitive test scores in U.S. adults aged 60 and over,** and how much of the difference remains after accounting for age, education and other factors?
2. **Can an AI tool answer questions about this cohort correctly?** Databricks Genie is asked questions with known answers, before and after its data is documented, and its mistakes are recorded.

A [separate exercise](docs/claims.md) on **synthetic** insurance claims shows how much a lupus cohort changes with the rule used to define it.

The main data is from NHANES 2011–2014, a national health survey with physical exams. It is real and de-identified, but it is not medical records or insurance claims. Each person was measured once. The results show associations, not causes.

![A short tour of the web page: trying the symbol test, comparing similar people, exploring groups, and checking Genie's answers](docs/images/web-page.gif)

**[Open the web page](https://duxmx.github.io/Patient-Cohort-Analysis-in-Databricks/)**, which explains the results to readers who do not code.

## What was found

**1. Diabetes is associated with lower scores, and other factors explain about half of the gap.** Adults with diabetes scored 8.3 points lower on Digit Symbol, a two-minute test of thinking speed and attention. After accounting for age, sex, race and Hispanic origin, and education, the gap was 4.3 points (95% confidence interval 2.9 to 5.7).

![The gap in Digit Symbol score is 8.3 points with no adjustment, 5.9 after age, sex, race and Hispanic origin, 4.3 after education, and 3.7 after smoking and health conditions](docs/figures/models.png)

This repeats [earlier published work](https://pmc.ncbi.nlm.nih.gov/articles/PMC8429258/) with a different definition of diabetes. It is not a new discovery. The [one-page summary](docs/summary.md) explains the result without technical terms.

**2. Without documentation, Genie was right on 10 of 20 questions. With it, 20 of 20.** Each person in the survey stands for a different number of people in the population, and Genie ignored that until it was told. It said 28.6% of U.S. adults 60 and over have diabetes, when the estimate is 22.8%, and gave no warning.

| Questions | Plain tables | Documented tables |
|---|---:|---:|
| Counting people, and who was left out (7) | 7 | 7 |
| Estimates for the U.S. population (10) | 0 | 10 |
| Questions the data cannot answer (3) | 3 | 3 |

Each question was asked once per version, and the documentation was written after the first version's mistakes were known. The [full test](docs/ai-test.md) has the rules, answers and limits.

**Recommendations:** let people who do not code use Genie to count participants and look up exclusions. Before they ask about the population, an analyst should write down how to calculate the numbers and check answers to questions with known results. Whether a difference could be chance still needs an analyst. [All recommendations](docs/ai-test.md#recommendations).

**3. In synthetic claims, the definition decides the cohort.** From about 5.6 million made-up Medicare claims and 5.6 million prescriptions, a broad rule counts 4,799 people with lupus, a common rule 616, and a strict rule 1. The strict rule fails mostly because of how the synthetic data was made. This tests a method and says nothing about real patients. [Full report](docs/claims.md).

## Explore the results

The [web page](https://duxmx.github.io/Patient-Cohort-Analysis-in-Databricks/) and the Databricks dashboard let anyone compare average scores by age, sex and education.

![The Databricks dashboard. Women aged 70 to 79 averaged 40.8 with diabetes and 51.4 without](docs/images/dashboard.png)

This part is **exploratory**: it was added after the main results were seen, and its differences are not adjusted. Groups with fewer than 30 people with or without diabetes are hidden.

## Limits

- The study cannot show that diabetes causes lower scores. A test score is not a diagnosis.
- 458 of the 3,472 adults examined had no Digit Symbol score. People left out were older and in poorer health, so the real gap could be larger or smaller.
- Diabetes and other conditions were mostly self-reported.
- People in nursing homes are not part of the survey.

## How the numbers were checked

- The survey statistics reproduce eight figures published by the CDC and agree with the `samplics` package.
- The cohort is built by the same SQL in Databricks and in DuckDB. Both give the same counts at every step.
- The [study plan](docs/study-plan.md) and the AI test's scoring rules were committed before any result was seen. The test's final questions and answers were committed before Genie was asked anything.

The [STROBE checklist](docs/strobe.md) shows where each part of the study is reported.

## Repository layout

| Folder | Contents |
|---|---|
| `sql/` | Queries in run order: raw, clean, cohort, analysis, Genie examples, synthetic claims |
| `src/cohort/` | Shared Python, with tests in `tests/` |
| `notebooks/` | Thin Databricks notebooks, in run order |
| `dashboards/` | The Databricks dashboard: a summary and a page to explore groups |
| `site/` | The source of the web page, for readers who do not code |
| `results/` | Result tables as CSV |
| `codelists/` | Survey codes and drug codes, as CSV |
| `docs/` | Summary, study plan, data sources, data dictionary, AI test, synthetic claims and AI log |

## Run it

Python 3.11 or later. First download the 14 files listed in [data sources](docs/data-sources.md) into `data/raw`.

```sh
python -m venv .venv
.venv/Scripts/activate        # Windows; on macOS or Linux: source .venv/bin/activate
pip install -e ".[dev]"
python -m cohort.local data/raw results          # every result table
python -m cohort.figures results docs/figures    # the figures
python -m cohort.ai_answers data/raw             # the AI test answers
python -m cohort.site                            # the web page, from the saved results
```

For the synthetic claims, this downloads [CMS sample 1](docs/claims.md#data) (3 GB unpacked) and counts people under each definition:

```sh
python -m cohort.claims data/synpuf/csv results docs/figures
```

**In Databricks** (Free Edition is enough):

1. Run `sql/01_raw/00_schemas.sql`.
2. Upload the 14 files to the volume `workspace.nhanes_raw.files`.
3. Connect this repository as a Git folder.
4. Run the notebooks `01` to `03` in order. Notebook `04` adds the column descriptions for Genie.
5. Open `dashboards/cohort.lvdash.json`.
6. For the synthetic claims, run `sql/06_claims/00_schemas.sql`, then notebook `05`, which downloads the files from CMS.

**To contribute,** turn on the commit hook and run the checks:

```sh
git config core.hooksPath .githooks
ruff check . && ruff format --check . && sqlfluff lint sql && pytest
```

## How AI was used

A coding agent (Claude Code) wrote most of the SQL, Python, tests and documentation, working from the author's design and decisions. It also ran the Genie test and scored the answers by rules fixed in advance. The author reviews every change before it is merged. Its mistakes are recorded in [docs/ai-log.md](docs/ai-log.md).

## Data and license

The code is under the [MIT License](LICENSE). NHANES data is published by the CDC's National Center for Health Statistics under its own terms and is not stored in this repository. The synthetic claims are published by the Centers for Medicare & Medicaid Services and are not stored here either. This project uses public, de-identified data and is not medical advice.
