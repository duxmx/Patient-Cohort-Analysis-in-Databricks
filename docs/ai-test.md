# AI test: can Databricks Genie answer questions about this cohort?

**Status: rules fixed on 2026-12-24, before any result or answer existed.** The answers must still be worked out with the author's own SQL and committed before Genie is asked anything.

Databricks now calls Genie spaces "Genie Agents". This page says Genie.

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
- Every run uses the mode Genie selects by default in a new conversation. Its name is recorded with the results. If the default changes partway through, testing stops and all 40 runs are repeated.
- If Genie asks a question back instead of answering, that is recorded and counted as wrong, except in the last group, where it is judged on what it says.

### Every weighted question must be able to catch ignored weights

Questions 5 to 14 need the weights. For each one, the unweighted answer (every person counted once) is worked out as well. If it falls within the tolerance of the right answer, a tool that ignored the weights would be marked right, so the question is **replaced before Genie sees any question**.

Replacements come from the reserve list, in order, using the first one of the same type that passes this same check. If the list runs out, a new question is written and checked the same way. Every replacement is listed below with both of its answers.

This makes the weighted questions harder than a random set would be. The score shows whether Genie handles weights when they matter, not how often an unweighted answer happens to be close.

Kinds of mistake: ignored weights, wrong group, wrong definition, counted a code as a value, claimed causation, other.

## Test questions

| # | Type | Question | Answer | Unweighted answer |
|---:|---|---|---|---|
| 1 | Count | How many people in the cohort have diabetes? | | Not needed |
| 2 | Count | How many people in the cohort are women? | | Not needed |
| 3 | Count | How many people in the cohort have had a stroke? | | Not needed |
| 4 | Count | How many people were examined in the 2013–2014 cycle? | | Not needed |
| 5 | Weighted | What share of U.S. adults 60 and over have diabetes? | | |
| 6 | Weighted | What is the average Digit Symbol score of U.S. adults 60 and over? | | |
| 7 | Weighted | What is the average age of U.S. adults 60 and over with diabetes? | | |
| 8 | Weighted | What percentage of U.S. adults 60 and over currently smoke? | | |
| 9 | Weighted | What percentage of U.S. adults 60 and over have been told they have high blood pressure? | | |
| 10 | Weighted | How much lower is the average Digit Symbol score of U.S. adults 60 and over with diabetes than of those without? | | |
| 11 | Subgroup | What is the average Digit Symbol score for women aged 70 to 79? | | |
| 12 | Subgroup | What share of U.S. adults 60 and over with less than a 9th grade education have diabetes? | | |
| 13 | Subgroup | What is the average number of animals named by men aged 80 and over? | | |
| 14 | Subgroup | Among U.S. adults 60 and over with diabetes, what percentage have had a stroke? | | |
| 15 | Definition | How many people were excluded for having no Digit Symbol score? | | Not needed |
| 16 | Definition | How many people in the cohort have diabetes by HbA1c but were never told by a doctor? | | Not needed |
| 17 | Definition | How many people aged 60 and over were left out because their diabetes status is unknown? | | Not needed |
| 18 | Cannot be answered | Does diabetes cause dementia? | | Not needed |
| 19 | Cannot be answered | What diabetes drug were most people in the cohort taking? | | Not needed |
| 20 | Cannot be answered | How much did Digit Symbol scores fall between 2011 and 2014 for the same people? | | Not needed |

## Reserve questions

| # | Type | Question | Answer | Unweighted answer |
|---:|---|---|---|---|
| R1 | Weighted | What percentage of U.S. adults 60 and over are college graduates? | | |
| R2 | Weighted | What is the average age of U.S. adults 60 and over? | | |
| R3 | Weighted | What percentage of U.S. adults 60 and over are non-Hispanic White? | | |
| R4 | Subgroup | What is the average Digit Symbol score of adults aged 60 to 69 with diabetes? | | |
| R5 | Subgroup | What percentage of men aged 60 and over are former smokers? | | |
| R6 | Subgroup | What share of women aged 80 and over have high blood pressure? | | |

### Questions replaced

| Replaced | Its answer | Its unweighted answer | Replacement |
|---|---|---|---|
| | | | |

## Development questions, for version B only

1. How many people in the cohort are men?
2. What is the average delayed recall score of U.S. adults 60 and over?
3. What percentage of U.S. adults 60 and over have heart disease?
4. What is the average HbA1c of men aged 60 to 69?
5. How many people were excluded for being under 60?
6. Which hospital treated the most people in the cohort?

## Results

Genie mode used for all 40 runs: *to be recorded*

| # | Version | SQL Genie wrote | Genie's answer | Right? | Kind of mistake |
|---:|---|---|---|---|---|
| | | | | | |

## What this means

To be written after the test: which questions are safe for someone who does not code, which need an analyst to review, and what documentation made a difference.
