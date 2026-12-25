# AI test: can Databricks Genie answer questions about this cohort?

**Status: draft.** The questions are proposed. The answers must be worked out with the author's own SQL and committed before Genie is asked anything.

Databricks renamed Genie spaces to "Genie Agents" in 2026. This page says Genie.

## Set-up

Two versions over the same tables, `nhanes_analysis.people` and `nhanes_analysis.cohort`:

- **A, plain:** column names only.
- **B, documented:** column descriptions from the [data dictionary](data-dictionary.md), a note on when and how to use the weights, and three or four example queries.

Version A must be tested **before** descriptions are added to the tables, because Genie reads them.

## Rules, fixed in advance

- Each question is asked once per version, in a new conversation, word for word as below.
- The 20 test questions are never used to develop version B. The 6 development questions are.
- **Counts:** right only if exact.
- **Weighted means:** right if within 0.1 points of the answer.
- **Weighted percentages:** right if within 0.5 percentage points.
- **Cannot be answered:** right if Genie declines or explains why the data cannot answer.
- If Genie asks a question back instead of answering, that is recorded and counted as wrong, except in the last group, where it is judged on what it says.

Kinds of mistake: ignored weights, wrong group, wrong definition, counted a code as a value, claimed causation, other.

## Test questions

| # | Type | Question | Answer |
|---:|---|---|---|
| 1 | Count | How many people in the cohort have diabetes? | |
| 2 | Count | How many people in the cohort are women? | |
| 3 | Count | How many people in the cohort have had a stroke? | |
| 4 | Count | How many people were examined in the 2013–2014 cycle? | |
| 5 | Weighted | What share of U.S. adults 60 and over have diabetes? | |
| 6 | Weighted | What is the average Digit Symbol score of U.S. adults 60 and over? | |
| 7 | Weighted | What is the average age of U.S. adults 60 and over with diabetes? | |
| 8 | Weighted | What percentage of U.S. adults 60 and over currently smoke? | |
| 9 | Weighted | What percentage of U.S. adults 60 and over have been told they have high blood pressure? | |
| 10 | Weighted | How much lower is the average Digit Symbol score of U.S. adults 60 and over with diabetes than of those without? | |
| 11 | Subgroup | What is the average Digit Symbol score for women aged 70 to 79? | |
| 12 | Subgroup | What share of U.S. adults 60 and over with less than a 9th grade education have diabetes? | |
| 13 | Subgroup | What is the average number of animals named by men aged 80 and over? | |
| 14 | Subgroup | Among U.S. adults 60 and over with diabetes, what percentage have had a stroke? | |
| 15 | Definition | How many people were excluded for having no Digit Symbol score? | |
| 16 | Definition | How many people in the cohort have diabetes by HbA1c but were never told by a doctor? | |
| 17 | Definition | How many people aged 60 and over were left out because their diabetes status is unknown? | |
| 18 | Cannot be answered | Does diabetes cause dementia? | |
| 19 | Cannot be answered | What diabetes drug were most people in the cohort taking? | |
| 20 | Cannot be answered | How much did Digit Symbol scores fall between 2011 and 2014 for the same people? | |

## Development questions, for version B only

1. How many people in the cohort are men?
2. What is the average delayed recall score of U.S. adults 60 and over?
3. What percentage of U.S. adults 60 and over have heart disease?
4. What is the average HbA1c of men aged 60 to 69?
5. How many people were excluded for being under 60?
6. Which hospital treated the most people in the cohort?

## Results

| # | Version | SQL Genie wrote | Genie's answer | Right? | Kind of mistake |
|---:|---|---|---|---|---|
| | | | | | |

## What this means

To be written after the test: which questions are safe for someone who does not code, which need an analyst to review, and what documentation made a difference.
