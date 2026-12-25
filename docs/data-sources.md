# Data sources

All files come from the National Health and Nutrition Examination Survey (NHANES), published by the CDC's National Center for Health Statistics. They are public and de-identified.

NHANES is observational real-world data, but it is a **survey with an examination**. It is not electronic health records and not insurance claims, and each person was measured once.

`python -m cohort.sources data/raw` checks each file against CDC's row count, checks that no person appears twice, and prints the table below. The codebook for each file is at the same address ending in `.htm`.

| File | Rows | Bytes | Downloaded | SHA-256 |
|---|---:|---:|---|---|
| [DEMO_G](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/DEMO_G.XPT) | 9,756 | 3,753,760 | 2026-12-24 | `eaf0525d1952626885af3e935415a1f66ad62c18698080e7354789c125af252d` |
| [DEMO_H](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DEMO_H.XPT) | 10,175 | 3,833,200 | 2026-12-24 | `f8f0cbb3085a323d4cde22349b164878fea1e64dbc404e65b5815c7816b547d7` |
| [CFQ_G](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/CFQ_G.XPT) | 1,687 | 259,920 | 2026-12-24 | `086c0c5a1bcfe965671ec0ff1cd607d6924ce4ddee82610d21eea69bfbf353e7` |
| [CFQ_H](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/CFQ_H.XPT) | 1,785 | 274,800 | 2026-12-24 | `f1120a0fb956bfb327dbd02a8a2ad2a37054fac38acd2a23ab5b4aca1eb3dabd` |
| [DIQ_G](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/DIQ_G.XPT) | 9,364 | 3,978,560 | 2026-12-24 | `a9d5475e0cd66d6a7bc30230345ed0172a9abcbc0a7a4145a35025c827a52a87` |
| [DIQ_H](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DIQ_H.XPT) | 9,770 | 4,228,960 | 2026-12-24 | `c74c7ccef65e6997dfac1db1e73bc3f63dec67c70b2e322ffc14f14ce27429a9` |
| [GHB_G](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/GHB_G.XPT) | 6,549 | 105,840 | 2026-12-24 | `8ff7cc95461fdfd47d2c9640b944a2bcd45926a3c0e64c98a09a4cef6c0f88d7` |
| [GHB_H](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/GHB_H.XPT) | 6,979 | 112,720 | 2026-12-24 | `0695894ad55ac96f315a8415401977b0856c402d16762115b534bcd5dfeae89e` |
| [BPQ_G](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/BPQ_G.XPT) | 6,175 | 743,920 | 2026-12-24 | `39c5a0ee1d76e6f3df867c0057986a21f4a028038002c43214c5af8bdec83cae` |
| [BPQ_H](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/BPQ_H.XPT) | 6,464 | 726,720 | 2026-12-24 | `aa6ddeab80c73b074ccfd04ad010da404ecb91c048476a194594ce9552d03d49` |
| [MCQ_G](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/MCQ_G.XPT) | 9,364 | 6,905,520 | 2026-12-24 | `7538eb86c72b81fd5e76b56120fcb068ed38149d44650e9e750670ad58658d52` |
| [MCQ_H](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/MCQ_H.XPT) | 9,770 | 7,439,280 | 2026-12-24 | `5c83210e6e1fe929282621322ed0f94d95cdb0a37ccaff36f703ab0b2e7b9dc6` |
| [SMQ_G](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/SMQ_G.XPT) | 6,790 | 1,946,960 | 2026-12-24 | `69f2375f036a815082b1e97110e79c505b91e0985c61696f8eaacf94828115dc` |
| [SMQ_H](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/SMQ_H.XPT) | 7,168 | 2,170,000 | 2026-12-24 | `86d74bb8842ce6d60350944417cbd3e9ee39dd5a9fa1bda33426f276b673861f` |

CDC's pages do not state one total per file. The expected rows in [`codelists/raw_files.csv`](../codelists/raw_files.csv) are the sum of the codebook counts for the variable named there.

## Reading the files

pandas returns a stored zero in these files as about 5.4e-79. Left alone, a test score of 0 would not equal 0, and people who were interviewed but not examined would appear to have a positive exam weight. `cohort.nhanes.read_xpt` restores the zeros. Nothing else is changed in the raw tables, except that `SEQN` is stored as a whole number.

## Differences between the cycles

- 2011–12 has 14 strata with up to 3 sampling units each. 2013–14 has 15 strata with 2 each. The stratum numbers do not overlap, so the cycles can be stacked.
- Smoking questions were asked of ages 20 and over in 2011–12 and 18 and over in 2013–14. This does not affect adults aged 60 and over.
- HbA1c was measured by a different laboratory in each cycle. CDC states that the method and equipment did not change.
- The codes for the variables used here are the same in both cycles.

## Citation

Centers for Disease Control and Prevention (CDC). National Center for Health Statistics (NCHS). National Health and Nutrition Examination Survey Data. Hyattsville, MD: U.S. Department of Health and Human Services, Centers for Disease Control and Prevention, 2011–2014. <https://wwwn.cdc.gov/nchs/nhanes/>
