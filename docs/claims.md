# Synthetic claims: the definition decides the cohort

> **Synthetic data.** These are made-up Medicare claims published by CMS for practice. The counts test a method. They say nothing about how common lupus is or how real patients are treated.

The rules and reasons are in the [plan](claims-plan.md), which I committed before counting anyone. Every number here comes from [`results/synthetic_claims.csv`](../results/synthetic_claims.csv).

## Result

**The same claims give 4,799, 616 or 1 person with lupus, depending on the definition.**

![Synthetic data. People counted: 4,799 with the broad definition, 616 with the common one and 1 with the strict one](figures/synthetic_claims.png)

| Definition | Rule | People | Share of A |
|---|---|---:|---:|
| **A, broad** | The code on at least one claim | 4,799 | 100% |
| **B, common** | One inpatient claim, or outpatient claims 30 days apart | 616 | 13% |
| **C, strict** | Three dates and an antimalarial prescription | 1 | under 0.1% |

| Meets | People |
|---|---:|
| A only | 4,183 |
| A and B, not C | 615 |
| A and C, not B | 0 |
| All three | 1 |

## Where people drop out

| To reach B | People left | Removed |
|---|---:|---:|
| Everyone in the 2008 file | 116,352 | |
| Has the code (**A**) | 4,799 | 111,553 |
| One inpatient claim, or two outpatient dates | 647 | 4,152 |
| Outpatient dates at least 30 days apart (**B**) | 616 | 31 |

| To reach C | People left | Removed |
|---|---:|---:|
| Everyone in the 2008 file | 116,352 | |
| Has the code (**A**) | 4,799 | 111,553 |
| Three or more dates | 39 | 4,760 |
| Filled an antimalarial (**C**) | 1 | 38 |

Almost all of the loss comes from asking for the code more than once. The 30-day gap removes only 31 people.

## Why the strict definition nearly disappears

Mostly because of how the data was made, not because definition C is wrong.

- **Repeat visits are rare.** 4,432 of the 4,799 people have the code on one date only. Lupus is a lifelong condition, so real patients would be expected to have it on many claims.
- **The link between diagnosis and drug is weak.** 190 of 4,799 people with the code (4.0%) filled an antimalarial, against 1,698 of the 111,553 without it (1.5%).

CMS says it built each synthetic person from at least three real donors and changed the dates between claims. That would break up one person's history in just this way, though the file cannot prove it.

This check was decided after seeing results.

## What this means for real claims

- **State the definition next to every count.** "People with lupus" means nothing without it.
- **Choose by the cost of being wrong.** In [one hospital's records](https://pmc.ncbi.nlm.nih.gov/articles/PMC5219863), one code was right 49% of the time. Three codes and an antimalarial were right 88% of the time, but found only 66% of patients. A broad rule suits a first count of who might be affected. A strict one suits a study of treatment, where including people without lupus would blur the result.
- **Check the definition on the data it will be used on.** Those percentages come from hospital records and cannot be moved to claims without a check against charts.
- **Check drug coverage before using a prescription rule.** 122 people under A had no drug coverage in the file, so they could never meet C.
- **Do not choose a definition using synthetic data.** This file is good for writing and testing the code. It cannot show which rule is best.

## Limits

- Admitting diagnoses are not counted. 70 people have the code only there.
- The file does not say where a carrier claim's service took place, so "outpatient" may include doctors' visits to people in hospital.
- Definition B's 30-day gap was added to a published rule. No study was found that checks this exact version.
- Definition C uses dates. The hospital study counted codes, and also tested leaving out people with scleroderma or dermatomyositis codes, which this does not do.

## How it was checked

- All eight files have the number of rows listed in CMS's user manual.
- The same SQL was run in Databricks and in DuckDB.
- A separate program, sharing no code with the SQL, gave the same count for every definition. It also showed that the plan had missed the admitting diagnosis on outpatient claims, which is now reported.
- Tests run the SQL on made-up people, one for each rule, including dates 29 and 30 days apart.

## Data

[CMS 2008–2010 DE-SynPUF, sample 1](https://www.cms.gov/data-research/statistics-trends-and-reports/medicare-claims-synthetic-public-use-files/cms-2008-2010-data-entrepreneurs-synthetic-public-use-file-de-synpuf/de10-sample-1). CMS's link for the 2010 beneficiary file is named `sample_20`, but it holds sample 1: the row count matches, and everyone in it is in the 2008 file.

Drug codes come from the National Library of Medicine's [RxNorm API](https://lhncbc.nlm.nih.gov/RxNav/APIs/api-RxNorm.getAllHistoricalNDCs.html). This product uses publicly available data from the U.S. National Library of Medicine (NLM), National Institutes of Health, Department of Health and Human Services; NLM is not responsible for the product and does not endorse or recommend this or any other product.
