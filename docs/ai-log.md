# AI log

I used an AI coding agent on this project. This is where it was wrong, or nearly wrong, and how the mistake was caught. Real entries only.

| Date | What happened | How it was caught |
|---|---|---|
| 2026-12-24 | The first version of the survey code passed the wrong kind of pandas object when grouping by stratum, so no estimate would run | The tests against `samplics` failed |
| 2026-12-24 | The agent pinned `samplics` as the survey package before learning that it is archived and that its regression cannot keep people outside the study group in the design | A warning on import, then reading its function signatures. The regression is now written out and checked against `samplics` and published CDC figures |
| 2026-12-24 | An automated summary of a long CDC codebook page left out that people who were not examined have an exam weight of 0 in 2011-12 | The summary marked the variable as unverified. Counting zeros in the file gave 418, the number not examined |
| 2026-12-24 | The agent reported that no commit held private information, after searching only the branches. GitHub also keeps a hidden test merge for each pull request, and those can carry the account's email address | A wider scan of every reference on GitHub, which I asked for before making the repository public |
| 2026-12-24 | The first dashboard rounded counts to thousands, so three different steps of the attrition table showed as 3.01K, 3.01K and 2.98K | Opening the dashboard and reading each number. It now shows exact counts |
| 2026-12-24 | The plan for the synthetic claims said only inpatient claims have an admitting diagnosis. Outpatient claims have one too, so 64 people were left out of a reported count. The definitions were not affected | A second program that recounted everything gave 70 people, not 6 |
