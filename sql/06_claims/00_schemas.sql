-- Synthetic Medicare claims, kept apart from NHANES.
CREATE SCHEMA IF NOT EXISTS workspace.synpuf_raw
COMMENT 'SYNTHETIC DATA. CMS DE-SynPUF sample 1, exactly as published. Never edited.';

CREATE SCHEMA IF NOT EXISTS workspace.synpuf_clean
COMMENT 'SYNTHETIC DATA. Claims that carry the lupus code.';

CREATE SCHEMA IF NOT EXISTS workspace.synpuf_analysis
COMMENT 'SYNTHETIC DATA. People under each lupus definition, and counts.';

-- notebooks/05_synthetic_claims.py downloads the CMS files to here.
CREATE VOLUME IF NOT EXISTS workspace.synpuf_raw.files;
