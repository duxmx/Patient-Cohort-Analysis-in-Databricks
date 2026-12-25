# Data dictionary

`workspace.nhanes_analysis.people` has one row for **everyone who was examined** in NHANES 2011–2014 (19,151 people). `workspace.nhanes_analysis.cohort` is the same table where `in_cohort` is true.

Codes are translated with [`codelists/survey_codes.csv`](../codelists/survey_codes.csv). "Refused" and "don't know" become missing (`NULL`).

| Column | Type | Source | Values | Missing means |
|---|---|---|---|---|
| `seqn` | integer | `SEQN` | One per person | Never missing |
| `cycle` | text | File | `2011-2012`, `2013-2014` | Never missing |
| `stratum` | integer | `SDMVSTRA` | 90–118 | Never missing |
| `psu` | integer | `SDMVPSU` | 1–3 | Never missing |
| `weight` | number | `WTMEC2YR / 2` | Above 0. People in the U.S. population this person stands for | Never missing |
| `age` | integer | `RIDAGEYR` | 0–80 years. **80 means 80 or over** | Never missing |
| `sex` | text | `RIAGENDR` | `male`, `female` | Never missing |
| `race` | text | `RIDRETH3` | Six groups of race and Hispanic origin | Never missing |
| `education` | text | `DMDEDUC2` | Five levels, `1 Less than 9th grade` to `5 College graduate` | Under 20, refused or don't know |
| `income_ratio` | number | `INDFMPIR` | Family income divided by the poverty level, 0–5. **5 means 5 or more** | Not reported |
| `smoking` | text | `SMQ020`, `SMQ040` | `never` (under 100 cigarettes in life), `former`, `current` | Not asked, refused or don't know |
| `diabetes` | yes/no | `DIQ010`, `LBXGH` | Told by a doctor, or HbA1c of 6.5% or higher | Status cannot be decided. See the study plan |
| `diabetes_diagnosed` | yes/no | `DIQ010` | Told by a doctor. Borderline counts as no | Refused, don't know or not asked |
| `high_blood_pressure` | yes/no | `BPQ020` | Told by a doctor | Refused, don't know or not asked |
| `heart_disease` | yes/no | `MCQ160B` to `MCQ160E` | Heart failure, coronary heart disease, angina or heart attack | No yes answer, and at least one missing |
| `stroke` | yes/no | `MCQ160F` | Told by a doctor | Refused, don't know or not asked |
| `hba1c` | number | `LBXGH` | Percent | Not measured |
| `digit_symbol` | number | `CFDDS` | Score, 0–133. **Main outcome** | Not tested, or failed the practice test |
| `delayed_recall` | number | `CFDCSR` | Words, 0–10 | Not tested or not finished |
| `animal_fluency` | number | `CFDAST` | Animals named in one minute | Not tested, or failed the practice test |
| `in_cohort` | yes/no | Study plan | In the study population | Never missing |
| `exclusion_reason` | text | Study plan | `under 60`, `no Digit Symbol score`, `diabetes status unknown`: the first that applies | In the cohort |

## `nhanes_analysis.attrition`

| Column | Meaning |
|---|---|
| `step` | 1, 2, 3 and so on, in the order of the study plan |
| `rule` | The rule applied |
| `people_left` | People remaining after it |
| `removed` | People it removed. 0 for the first step |
