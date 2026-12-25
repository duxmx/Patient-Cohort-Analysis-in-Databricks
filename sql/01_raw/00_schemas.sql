-- One schema per layer. Each layer is built only from the one before it.
CREATE SCHEMA IF NOT EXISTS workspace.nhanes_raw
COMMENT 'NHANES 2011-2014 files exactly as CDC published them. Never edited.';

CREATE SCHEMA IF NOT EXISTS workspace.nhanes_clean
COMMENT 'Decoded NHANES values, one row per person.';

CREATE SCHEMA IF NOT EXISTS workspace.nhanes_analysis
COMMENT 'Analysis table, cohort view and results.';

-- The CDC .XPT files are uploaded here.
CREATE VOLUME IF NOT EXISTS workspace.nhanes_raw.files;
