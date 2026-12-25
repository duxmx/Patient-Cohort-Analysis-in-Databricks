# Study plan

Written and committed before any result by diabetes status was looked at. Later changes are listed at the end with a date, and anything decided after seeing results is labeled "decided after seeing results".

## Question

Among U.S. adults aged 60 and over, is diabetes associated with lower scores on a test of processing speed and attention, and how much of the difference remains after accounting for age, education and other factors?

This is a replication with a different definition, not a discovery. Casagrande and others (2021) studied the same survey.

## Data and design

NHANES 2011–2012 and 2013–2014, a cross-sectional survey with an examination. Each person was measured once, so the study cannot show which came first and cannot show cause.

- **Weights:** `WTMEC2YR / 2`, because the tests were done at the exam and two cycles are combined.
- **Standard errors:** Taylor linearization with `SDMVSTRA` and `SDMVPSU`, with PSUs minus strata as degrees of freedom.
- **Design:** everyone who was examined stays in the design. The cohort is marked, not cut out.

## Population

Examined (`RIDSTATR = 2`), aged 60 or over, with a valid Digit Symbol score and known diabetes status. Exclusions are applied in this order, and each person gets the first reason that applies:

1. Not examined (kept out of the analysis table)
2. Under 60
3. No Digit Symbol score
4. Diabetes status unknown

People missing a covariate stay in the cohort. They are left out of the models, as described under Missing data.

## Diabetes

**Yes** if a doctor said so (`DIQ010 = 1`) **or** HbA1c is 6.5% or higher (`LBXGH >= 6.5`). Otherwise:

| Doctor's answer | HbA1c under 6.5% | HbA1c missing |
|---|---|---|
| Yes | yes | yes |
| No | no | no |
| Borderline | no | unknown |
| Refused, don't know, missing | no | unknown |

"No" with HbA1c missing counts as no, which may misclassify a few people with undiagnosed diabetes. Their number is reported, and sensitivity check 2 leaves them out.

## Outcomes

| | Test | Variable | Range |
|---|---|---|---|
| **Main** | Digit Symbol Substitution | `CFDDS` | 0–133 |
| Secondary | CERAD delayed recall | `CFDCSR` | 0–10 |
| Secondary | Animal Fluency | `CFDAST` | 0 and up |

A test score is not a diagnosis.

## Models

Weighted linear regression. The estimate is the difference in mean score, diabetes minus no diabetes, with a 95% confidence interval.

1. No adjustment
2. Age, sex, race and Hispanic origin
3. **Main model:** Model 2 plus education
4. Model 3 plus smoking, high blood pressure, heart disease and stroke

| Covariate | Source | Form |
|---|---|---|
| Age | `RIDAGEYR` | Years and years squared. 80 means 80 or over |
| Sex | `RIAGENDR` | Two groups |
| Race and Hispanic origin | `RIDRETH3` | Six groups |
| Education | `DMDEDUC2` | Five groups |
| Smoking | `SMQ020`, `SMQ040` | Never, former, current |
| High blood pressure | `BPQ020` | Told by a doctor |
| Heart disease | `MCQ160B`, `C`, `D`, `E` | Yes if any of heart failure, coronary heart disease, angina or heart attack; no if all four are no; otherwise missing |
| Stroke | `MCQ160F` | Told by a doctor |

**Why Model 3 is the main one.** High blood pressure, heart disease and stroke may lie on the path from diabetes to lower scores. If they do, adjusting for them removes part of the association being studied. They may also be common causes of both, in which case leaving them out leaves some confounding. The data cannot settle this, so Model 4 is a sensitivity check. If Models 3 and 4 differ, both are discussed.

Income is not in the four models. Low income can be a result of poor health as well as a cause, and it is missing more often than the other covariates. Sensitivity check 4 adds it.

## Missing data

- Refused and don't know are missing, not values.
- **All four models use the same people:** those in the cohort with every Model 4 covariate. Otherwise a change between models could come from a change in who is counted. The number this removes is reported, and sensitivity check 3 uses everyone available instead.
- A table compares people included and excluded among everyone examined aged 60 or over.
- People with no Digit Symbol score include those who failed the practice test. CDC warns that non-response may be related to cognition, so the people missing are likely to have lower scores. If diabetes is more common among them, the study will probably **understate** the difference.

## Sensitivity checks

All use the main outcome, Digit Symbol. Model 4 is also a sensitivity check, as explained above.

1. **Doctor's diagnosis alone** as the definition of diabetes. Models 1 to 4.
2. **Without untested "no" answers:** leaves out people whose doctor's answer is no and whose HbA1c is missing. Models 1 to 4.
3. **Everyone available:** Models 1 to 3, each on everyone in the cohort who has the covariates that model needs.
4. **Income:** Model 3 plus the ratio of family income to the poverty level (`INDFMPIR`, 0 to 5, where 5 means 5 or more), among people in the models who have an income value. Model 3 is run again on these same people, so that the effect of adding income is not mixed up with the effect of losing people.

These checks show how much the main estimate depends on the choices made. They do not replace it, whichever way they come out.

## Comparison with published work

From Table 2 of Casagrande and others (2021), mean Digit Symbol score (95% CI):

| | Diabetes | Normal blood sugar |
|---|---|---|
| Unadjusted | 45.6 (43.5–47.8) | 54.4 (50.4–58.5) |
| Adjusted for age, race and sex | 47.1 (45.5–48.8) | 52.3 (48.5–56.1) |
| Plus education and income | 48.3 (46.7–49.8) | 51.3 (47.9–54.7), not significant |
| Fully adjusted | 48.8 (47.0–50.6) | 51.2 (48.4–54.1), not significant |

An exact match is not expected. They also used fasting glucose, compared with normal blood sugar rather than everyone without diabetes, and had a smaller sample (1,552). Because our comparison group includes prediabetes, which scored between the two, our unadjusted gap should be **smaller** than their 8.8 points. The same direction is expected, with a gap that shrinks after adjustment.

## Empty tables

**Attrition**

| Rule | People left | Removed |
|---|---:|---:|
| In the 2011–2014 files | | |
| Examined | | |
| Aged 60 or over | | |
| Has a Digit Symbol score | | |
| Diabetes status known (**cohort**) | | |
| Has every covariate (**models**) | | |

**Table 1. The cohort, weighted**

| | Diabetes | No diabetes |
|---|---:|---:|
| People (unweighted) | | |
| Mean age | | |
| Women, % | | |
| Race and Hispanic origin, % | | |
| Education, % | | |
| Current smoker, % | | |
| High blood pressure, % | | |
| Heart disease, % | | |
| Stroke, % | | |
| Mean Digit Symbol score | | |

**Table 2. Difference in score, diabetes minus no diabetes**

| Model | Digit Symbol (main) | CERAD delayed recall | Animal Fluency |
|---|---:|---:|---:|
| 1. No adjustment | | | |
| 2. Age, sex, race and Hispanic origin | | | |
| 3. Plus education (**main**) | | | |
| 4. Plus smoking and conditions | | | |

**Table 3. Sensitivity checks, Digit Symbol**

| Check | Model | People | Difference (95% CI) |
|---|---|---:|---:|
| 1. Doctor's diagnosis alone | 1 to 4 | | |
| 2. Without untested "no" answers | 1 to 4 | | |
| 3. Everyone available | 1 to 3 | | |
| 4. Income: Model 3, same people | 3 | | |
| 4. Income: Model 3 plus income ratio | 3 + income | | |

**Table 4. Included and excluded people aged 60 or over.** Same rows as Table 1.

**Table 5. How many people each choice affects**

| | People |
|---|---:|
| In the cohort | |
| Doctor's answer is no, HbA1c missing | |
| Missing a Model 4 covariate, so not in the models | |
| In the models | |
| In the cohort, no income value | |
| In the models, no income value | |

No table shows a group of fewer than 10 people.

## References

- Casagrande SS, Lee C, Stoeckel LE, Menke A, Cowie CC. Cognitive function among older adults with diabetes and prediabetes, NHANES 2011–2014. *Diabetes Res Clin Pract.* 2021;178:108939. [PMC8429258](https://pmc.ncbi.nlm.nih.gov/articles/PMC8429258/)
- Brody DJ, Kramarow EA, Taylor CA, McGuire LC. Cognitive performance in adults aged 60 and over: National Health and Nutrition Examination Survey, 2011–2014. *National Health Statistics Reports* no. 126. 2019. [PDF](https://www.cdc.gov/nchs/data/nhsr/nhsr126-508.pdf)

## Changes to this plan

**2026-12-24, before any score was compared by diabetes status.** Only counts of people had been looked at: how many had HbA1c missing, a covariate missing or income missing.

- Kept "no" for people whose doctor's answer is no and whose HbA1c is missing. Added sensitivity check 2, which leaves them out.
- Kept the same people in all four models. Added sensitivity check 3, which uses everyone available.
- Added sensitivity check 4, on income.
- Added Table 5, so the number of people each choice affects is always reported.

**2026-12-24, decided after seeing results.** Exploratory only. No planned result changed.

- Added a table of average scores by age group, sex and education, for the web page and dashboard. The differences are not adjusted, no hypothesis is tested, and with this many groups some differences will appear by chance. A group is hidden unless it has at least 30 people with diabetes and 30 without, and counts are rounded to the nearest 10.
