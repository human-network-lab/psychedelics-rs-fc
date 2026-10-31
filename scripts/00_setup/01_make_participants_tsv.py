"""
Build config/participants.tsv from the raw scheduling spreadsheet.

Reads subjects.source_xlsx (a scheduling sheet, not a clean table -- see
src/psychedelics_rs_fc/participants.py for what gets cleaned/dropped and
docs/decisions/007_participant_exclusions.md for why sub-54 and sub-64 are
excluded), cross-checks the resulting subject list against the fMRIPrep
derivatives folder, and writes subjects.file.

Usage
-----
    python 01_make_participants_tsv.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.participants import clean_participants


def run(config: dict) -> None:
    source_path = Path(config["subjects"]["source_xlsx"])
    raw = pd.read_excel(source_path)

    clean = clean_participants(raw)

    missing_fields = clean[clean["age"].isna() | clean["sex"].isna()]
    if not missing_fields.empty:
        sys.exit(
            f"Rows with missing age/sex after cleaning, needs manual review:\n{missing_fields}"
        )

    fmriprep_dir = Path(config["paths"]["fmriprep"])
    fmriprep_subs = {
        p.name
        for p in fmriprep_dir.iterdir()
        if p.is_dir() and p.name.startswith("sub-")
    }
    participant_subs = set(clean["sub"])

    only_in_participants = participant_subs - fmriprep_subs
    only_in_fmriprep = fmriprep_subs - participant_subs
    if only_in_participants:
        print(
            f"[WARN] in participants.tsv but no fMRIPrep folder: {sorted(only_in_participants)}"
        )
    if only_in_fmriprep:
        print(
            f"[WARN] fMRIPrep folder exists but not in participants.tsv: {sorted(only_in_fmriprep)}"
        )

    out_path = Path(config["subjects"]["file"])
    clean.to_csv(out_path, sep="\t", index=False)

    n_users = (clean["group"] == "users").sum()
    n_nonusers = (clean["group"] == "nonusers").sum()
    print(
        f"wrote {out_path} ({len(clean)} participants: {n_users} users, {n_nonusers} nonusers)"
    )


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
