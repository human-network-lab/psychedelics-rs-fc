"""What the preregistration fixes for the group comparisons, in one place.

The ANCOVA covariates (OSF 28mjc, §3; the exploratory tests use the same,
decision 014), the four confirmatory families with their output folders and
outcomes (FDR within each family, decision 004), the seeds behind H3 and H4,
and the one-tailed tests (H4a/b, decision 005). The scripts read these;
nothing else defines them.
"""

from __future__ import annotations

COVARIATES = ["age", "sex", "mean_fd"]

# family -> (folder under outputs/confirmatory, outcomes in the order of the files)
FAMILIES = {
    "h1": ("h1_within_dmn", ["h1a", "h1b"]),
    "h2": ("h2_dmn_between", ["h2a", "h2b"]),
    "h3": ("h3_seed_emotional", ["amygdala", "dACC", "DLPFC", "mPFC", "PCC"]),
    "h4": ("h4_subcortical", ["h4a", "h4b", "h4c"]),
}
FOLDERS = {family: folder for family, (folder, _) in FAMILIES.items()}

# H3: the five seeds are the outcomes. H4: outcome -> subcortical seed.
H3_SEEDS = FAMILIES["h3"][1]
H4_SEEDS = {"h4a": "caudate", "h4b": "putamen", "h4c": "thalamus"}

# Registered one-tailed tests (users > non-users); every other test is two-tailed.
ONE_TAILED = {"h4a": "greater", "h4b": "greater"}
