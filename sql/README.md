# SQL

Run in folder order. Each layer reads only from the one before it.

| Folder | Builds |
|---|---|
| `01_raw` | Schemas and the volume. The raw tables come from `notebooks/01_load_raw.py` |
| `02_clean` | `nhanes_clean.people`: decoded values, one row per person |
| `03_cohort` | `nhanes_analysis.people`, `nhanes_analysis.cohort` and `nhanes_analysis.attrition` |
| `04_analysis` | Answers to the AI test questions |
| `05_genie` | Example queries given to Genie in version B |
| `06_claims` | **Synthetic data.** Lupus claims, people under each definition, and counts. Kept in the `synpuf_` schemas and run by `notebooks/05_synthetic_claims.py` |

`notebooks/02_build_cohort.py` runs the files in `02_clean` and `03_cohort` in order and checks the results.
