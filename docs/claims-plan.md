# Claims plan: how much does a lupus cohort depend on its definition?

> **Synthetic data.** This part uses made-up Medicare claims published by CMS for practice. It tests a method. It says nothing about how common lupus is or how real patients are treated.

Written and committed before anyone was counted by definition. Later changes are listed at the end.

## Question

In insurance claims there is no box that says "has lupus". There are only codes on bills, and a code can be there because a doctor was checking for lupus and ruled it out. How much does the number of people counted as having lupus change with the rule used to read the codes?

## Data

CMS 2008–2010 Data Entrepreneurs' Synthetic Public Use File (DE-SynPUF), sample 1 only. The eight files hold about 5.6 million medical claims and 5.6 million prescription records for 116,352 made-up people. The tables are kept in their own schemas, apart from NHANES.

CMS built each synthetic person from parts of several real people's claims, removed rare codes and changed dates. Its [user manual](https://www.cms.gov/research-statistics-data-and-systems/downloadable-public-use-files/synpufs/downloads/synpuf_dug.pdf) says that using the file to draw conclusions about Medicare beneficiaries is misleading. What the file does keep is the structure of real claims, so code written for it should run on the real ones.

## Definitions

The lupus code is ICD-9 `710.0`, stored without the point as `7100`.

| Definition | Rule |
|---|---|
| **A, broad** | The code on at least one claim |
| **B, common** | The code on at least one inpatient claim, **or** on outpatient claims at least 30 days apart |
| **C, strict** | The code on three or more different dates, **and** at least one filled prescription for an antimalarial |

How the words are read:

- **Outpatient** means the outpatient and carrier files together. Carrier claims are mostly from doctors. The file does not say where a carrier claim's service took place, so some may be for people in hospital.
- **On a claim** means any diagnosis position, including the diagnosis for each line of a carrier claim. The admitting diagnosis on inpatient claims is not used, because it is what was suspected on arrival. The number of people this leaves out is reported.
- **Date** is the claim's start date. Several claims on one date count once, so one visit billed twice is not two pieces of evidence.
- **Antimalarial** means hydroxychloroquine, chloroquine or quinacrine, as in Barnado and others. Drugs are matched by National Drug Code, using every code the National Library of Medicine's RxNorm has linked to these products, current or retired: [`antimalarial_ndcs.csv`](../codelists/antimalarial_ndcs.csv).

## Where the definitions come from

[Barnado and others (2017)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5219863) compared codes with patients' charts at one hospital:

| Rule | Share who really had lupus | Share of lupus patients found |
|---|---:|---:|
| One or more codes | 49% | Not reported |
| Two or more codes | 65% | 86% |
| Three or more codes | 75% | 77% |
| Three or more codes and an antimalarial | 88% | 66% |

The last rule reached 91% when people with codes for scleroderma or dermatomyositis were left out, and 88% when checked on a second group. Those exclusions are not part of definition C.

These figures come from hospital records, not claims, and counted codes rather than dates. They show the direction of the trade-off. They are **not** estimates for this data.

**Definition B** follows [Furst and others (2013)](https://pubmed.ncbi.nlm.nih.gov/23042822/), who used one inpatient claim or two office or emergency visits in managed-care claims. The 30-day gap is added here. [Feldman and others (2013)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3733212) used a gap of the same length, with three codes, to remove people who were only being tested for lupus. No source was found that checks this exact combination against charts. The version without the gap is reported beside it.

## First check

If fewer than 100 people have the code at all, the work stops.

## What will be reported

1. People counted under A, B and C.
2. The overlap between definitions.
3. The steps from everyone in the file to each definition.
4. How the choices matter: B without the 30-day gap, C without the prescription, and people with only an admitting diagnosis.
5. How many people under A never had drug coverage in the file, since they cannot meet definition C whatever their condition.

No rates, treatment patterns or outcomes are reported. Small counts are shown, because these are not real people.

## Empty tables

| Definition | People | Share of A |
|---|---:|---:|
| A, broad | | |
| B, common | | |
| C, strict | | |

| Meets | People |
|---|---:|
| A only | |
| A and B, not C | |
| A and C, not B | |
| All three | |

## Changes to this plan

**2026-12-24, decided after seeing results.** Definitions A, B and C and their counts did not change.

- Outpatient claims also have an admitting diagnosis. It is left out like the inpatient one, and the number of people reported covers both. A separate recount found this.
- Added a data check after definition C came out far smaller than expected: how many people under A have the code on one date only, and how many people under A and outside it filled an antimalarial.
