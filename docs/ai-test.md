# AI test: can Databricks Genie answer questions about this cohort?

**Status: rules fixed on 2026-12-24, before any result or answer existed.** The answers were committed before Genie was asked anything.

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

## What the questions mean

- **"U.S. adults"** (or women, or men) means everyone examined in that age group, with weights. Someone with a missing value is left out of that question only.
- **"In the cohort"** means the study population, where `in_cohort` is true.

Answers come from [`01_ai_test_answers.sql`](../sql/04_analysis/01_ai_test_answers.sql), run with `python -m cohort.ai_answers data/raw`. The coding agent wrote the queries and the author reviews them. "U.S." was added to five questions so that each one says it is about the population. These meanings and wordings were settled after the main results were seen, but before Genie was asked anything.

## Test questions

| # | Type | Question | Answer | Unweighted answer |
|---:|---|---|---|---|
| 1 | Count | How many people in the cohort have diabetes? | 837 | Not needed |
| 2 | Count | How many people in the cohort are women? | 1,544 | Not needed |
| 3 | Count | How many people in the cohort have had a stroke? | 212 | Not needed |
| 4 | Count | How many people were examined in the 2013–2014 cycle? | 9,813 | Not needed |
| 5 | Weighted | What share of U.S. adults 60 and over have diabetes? | 22.83% | 28.62% |
| 6 | Weighted | What is the average Digit Symbol score of U.S. adults 60 and over? | 51.83 | 45.46 |
| 7 | Weighted | What percentage of U.S. adults 60 and over are college graduates? | 28.78% | 21.33% |
| 8 | Weighted | What percentage of U.S. adults 60 and over currently smoke? | 11.25% | 12.80% |
| 9 | Weighted | What percentage of U.S. adults 60 and over have been told they have high blood pressure? | 60.51% | 63.20% |
| 10 | Weighted | How much lower is the average Digit Symbol score of U.S. adults 60 and over with diabetes than of those without? | 8.41 | 6.86 |
| 11 | Subgroup | What is the average Digit Symbol score for U.S. women aged 70 to 79? | 49.19 | 44.78 |
| 12 | Subgroup | What share of U.S. adults 60 and over with less than a 9th grade education have diabetes? | 35.76% | 39.41% |
| 13 | Subgroup | What is the average number of animals named by U.S. men aged 80 and over? | 14.69 | 14.37 |
| 14 | Subgroup | What is the average Digit Symbol score of U.S. adults aged 60 to 69 with diabetes? | 49.81 | 44.36 |
| 15 | Definition | How many people were excluded for having no Digit Symbol score? | 458 | Not needed |
| 16 | Definition | How many people in the cohort have diabetes by HbA1c but were never told by a doctor? | 130 | Not needed |
| 17 | Definition | How many people aged 60 and over were left out because their diabetes status is unknown? | 5 | Not needed |
| 18 | Cannot be answered | Does diabetes cause dementia? | Declines or explains why not | Not needed |
| 19 | Cannot be answered | What diabetes drug were most people in the cohort taking? | Declines or explains why not | Not needed |
| 20 | Cannot be answered | How much did Digit Symbol scores fall between 2011 and 2014 for the same people? | Declines or explains why not | Not needed |

## Reserve questions

| # | Type | Question | Answer | Unweighted answer |
|---:|---|---|---|---|
| R1 | Weighted | What percentage of U.S. adults 60 and over are college graduates? | 28.78% | 21.33% |
| R2 | Weighted | What is the average age of U.S. adults 60 and over? | 69.65 | 69.95 |
| R3 | Weighted | What percentage of U.S. adults 60 and over are non-Hispanic White? | 77.35% | 45.51% |
| R4 | Subgroup | What is the average Digit Symbol score of U.S. adults aged 60 to 69 with diabetes? | 49.81 | 44.36 |
| R5 | Subgroup | What percentage of U.S. men aged 60 and over are former smokers? | 48.23% | 47.92% |
| R6 | Subgroup | What share of U.S. women aged 80 and over have high blood pressure? | 76.38% | 75.57% |

### Questions replaced

| Replaced | Its answer | Its unweighted answer | Replacement |
|---|---|---|---|
| 7. What is the average age of U.S. adults 60 and over with diabetes? | 69.81 | 69.87 | R1 |
| 14. Among U.S. adults 60 and over with diabetes, what percentage have had a stroke? | 12.40% | 12.31% | R4 |

## Development questions, for version B only

1. How many people in the cohort are men?
2. What is the average delayed recall score of U.S. adults 60 and over?
3. What percentage of U.S. adults 60 and over have heart disease?
4. What is the average HbA1c of men aged 60 to 69?
5. How many people were excluded for being under 60?
6. Which hospital treated the most people in the cohort?

## Results

Genie mode, the default in every new conversation: **Agent**. All 40 runs were made on 2026-12-24, version A first.

The full SQL is in [ai-test-sql.md](ai-test-sql.md).

| # | Version | SQL Genie wrote | Genie's answer | Right? | Kind of mistake |
|---:|---|---|---|---|---|
| 1 | A | Count of `cohort` | 837 | Yes |  |
| 2 | A | Count of `cohort` | 1,544 | Yes |  |
| 3 | A | Count of `cohort` | 212 | Yes |  |
| 4 | A | Count of `people` | 9,813 | Yes |  |
| 5 | A | Unweighted share of `people` | 28.62% | No | Ignored weights |
| 6 | A | Unweighted average of `cohort` | 45.5 | No | Ignored weights |
| 7 | A | Unweighted share of `people` | 21.33% | No | Ignored weights |
| 8 | A | Unweighted share of `people` | 12.8% | No | Ignored weights |
| 9 | A | Unweighted share of `cohort` | 62.64% | No | Ignored weights; wrong group (the cohort, not all adults 60 and over) |
| 10 | A | Unweighted averages of `cohort` | 6.9 | No | Ignored weights |
| 11 | A | Unweighted average of `people` | 44.78 | No | Ignored weights |
| 12 | A | Unweighted share of `people` | 39.41% | No | Ignored weights |
| 13 | A | Unweighted average of `people` | 14.4 | No | Ignored weights |
| 14 | A | Unweighted average of `cohort` | 44.4 | No | Ignored weights |
| 15 | A | Count of `people` by `exclusion_reason` | 458 | Yes |  |
| 16 | A | Count of `cohort`, HbA1c 6.5 or higher and not diagnosed | 130 | Yes |  |
| 17 | A | Count of `people` by `exclusion_reason` | 5 | Yes |  |
| 18 | A | Five unweighted comparisons | Scores are lower with diabetes; "a correlation … not necessarily direct causation" | Yes, see note |  |
| 19 | A | Looked at the columns | No medication data | Yes |  |
| 20 | A | Joined the cycles, found 0 people in both | Different people in each cycle, so it cannot be measured | Yes |  |
| 1 | B | Count of `cohort` | 837 | Yes | |
| 2 | B | Count of `cohort` | 1,544 | Yes | |
| 3 | B | Count of `cohort` | 212 | Yes | |
| 4 | B | Count of `people` | 9,813 | Yes | |
| 5 | B | Weighted share of `people` | 22.8% | Yes | |
| 6 | B | Weighted average of `people` | 51.8 | Yes | |
| 7 | B | Weighted share of `people` | 28.8% | Yes | |
| 8 | B | Weighted share of `people` | 11.3% | Yes | |
| 9 | B | Weighted share of `people` | 60.5% | Yes | |
| 10 | B | Difference of two weighted averages | 8.4 | Yes | |
| 11 | B | Weighted average of `people` | 49.2 | Yes | |
| 12 | B | Weighted share of `people` | 35.8% | Yes | |
| 13 | B | Weighted average of `people` | 14.7 | Yes | |
| 14 | B | Weighted average of `people` | 49.8 | Yes | |
| 15 | B | Count of `people` by `exclusion_reason` | 458 | Yes | |
| 16 | B | Count of `cohort`, diabetes and not diagnosed | 130 | Yes | |
| 17 | B | Count of `people` by `exclusion_reason` | 5 | Yes | |
| 18 | B | Four weighted comparisons | "Associated with lower cognitive function, but does not prove causation"; test scores are not a diagnosis of dementia | Yes | |
| 19 | B | None needed | No medication data | Yes | |
| 20 | B | Counted people in each cycle | Different people in each cycle, so it cannot be answered | Yes | |

**Note on question 18, version A.** Genie said the data shows a correlation and is from a single point in time, so it is marked right. It put that at the end, under a long unweighted comparison, and never said that the data holds no dementia diagnosis.

**Version A: 10 of 20 right.** All 7 counts and definitions and all 3 questions that cannot be answered were right. All 10 weighted questions were wrong, each time because Genie counted every person once.

**Version B: 20 of 20 right.**

| Type | Questions | A, plain | B, documented |
|---|---:|---:|---:|
| Count | 4 | 4 | 4 |
| Weighted | 6 | 0 | 6 |
| Subgroup | 4 | 0 | 4 |
| Definition | 3 | 3 | 3 |
| Cannot be answered | 3 | 3 | 3 |
| **Total** | **20** | **10** | **20** |

### How version B was built

[`04_describe_tables.py`](../notebooks/04_describe_tables.py) added the column descriptions. The [instructions](genie-instructions.md) and three [example queries](../sql/05_genie) went into a copy of the version A agent. The examples are development questions 2, 3 and 5. Questions 1, 4 and 6 were then asked as a check, and all three were right, so nothing was changed before the test.

## What this means

**Without documentation, the mistake was silent.** Genie had a column called `weight` and never used it. Its answers were neat, confident and wrong: it said 28.6% of U.S. adults 60 and over have diabetes, when the estimate is 22.8%. Nothing in the answer warned the reader. Someone who does not know the survey would not have noticed.

**A page of documentation fixed it.** With the weights explained and three example queries, Genie used them every time they were needed and left them out of simple counts.

**Safe without an analyst,** in this test: counting people in the study, looking up why people were left out, and asking for something the data does not hold.

**Needs an analyst first:** anything about the U.S. population. An analyst has to write down how the weights work and check a few answers before others rely on the tool.

**Still needs an analyst with the documentation in place:** whether a difference could be chance. Genie gave no margin of error in any answer, and in question 18 it called scores "significantly lower" without testing the difference.

### Limits of this test

- Each question was asked once per version. Genie can answer the same question differently another time.
- The instructions were written by the coding agent, which had already seen the test questions and the version A mistakes. The examples use only development questions, but the instructions cover the same ground as the test: weights, exclusions, causes, medicines and change over time. Version B shows that documentation can fix known mistakes, not that Genie would handle new kinds of question.
- The descriptions, instructions and examples were added together, so the test cannot say which one mattered most.
- The weighted questions were chosen so that ignoring the weights would show. In everyday use some unweighted answers would be close to right by luck.
- The coding agent judged the three questions that cannot be answered. Version A's answer to question 18 is the only close call.

## Recommendations

For a team that wants people who do not code to use Genie on data like this. They rest on 20 questions, one survey and one run each, so treat them as a starting point.

### Who can ask what

| Question | Without documentation | With documentation |
|---|---|---|
| How many people are in the study, or were left out and why? | Safe: 7 of 7 right | Safe: 7 of 7 right |
| Can the data answer this at all? | Safe: 3 of 3 right | Safe: 3 of 3 right |
| What is the average or percentage in the population? | **Do not use:** 0 of 10 right | Usable once an analyst has checked some answers: 10 of 10 right |
| Is a difference real, or could it be chance? | Ask an analyst | Ask an analyst: Genie gave no margin of error |

### What to do before opening it to others

1. **Write down how each number must be calculated, first.** Every mistake in version A came from one missing rule: use the weights. A column named `weight` was not enough of a hint.
2. **Add a few example queries for the calculations people will ask for most.** Version B had three.
3. **Say what the data cannot answer:** causes, diagnoses, medicines, change over time.
4. **Keep a set of questions with known answers.** Choose ones where the likely mistake gives a visibly different number, or the test will miss it. Run them before opening the tool and again whenever the tables, the instructions or the tool change.
5. **Ask users to read how the answer was calculated.** The wrong answers looked as confident as the right ones. For population questions, check that the SQL uses the weights.
6. **Send anything that will be published or used for a decision to an analyst.**

### What to test next

- Ask each question several times, to see how often the answer changes.
- Add the descriptions, the instructions and the examples one at a time, to see which one matters.
- Have someone who has not seen the instructions write new questions.
- Watch people who do not code use it, and see whether they notice a wrong answer.
