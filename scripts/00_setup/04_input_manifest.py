"""
Input manifest: SHA-256 checksums of every file the pipeline reads.

Lists, for every subject folder in paths.fmriprep, the preprocessed BOLD run,
its brain mask and its confounds table; the behavioural table
(subjects.behaviour_csv); the participant sheet (subjects.source_xlsx); and
the files of the E6 atlases in paths.atlases. Paths are recorded relative to
these roots, so the manifest does not depend on where the data are stored.

Someone who receives the data can run this script with --check to confirm
that their copy is identical to the one behind the reported results.

Inputs:
    paths.fmriprep, paths.atlases, subjects.behaviour_csv, subjects.source_xlsx

Outputs:
    docs/input_manifest.tsv (committed; no data, only names, sizes and hashes)

Usage
-----
    python 04_input_manifest.py          # write docs/input_manifest.tsv
    python 04_input_manifest.py --check  # compare the current files with it
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import (
    BOLD_SUFFIX,
    MASK_SUFFIX,
    RAW_CONFOUNDS_SUFFIX,
    find_subjects,
)
from psychedelics_rs_fc.manifest import compare_manifests, manifest_rows

MANIFEST_PATH = Path(__file__).resolve().parents[2] / "docs" / "input_manifest.tsv"
ATLAS_FOLDERS = ["saranathan2021", "tian2020"]


def build_manifest(config: dict) -> pd.DataFrame:
    fmriprep_dir = Path(config["paths"]["fmriprep"])
    fmriprep_files = [
        sub_dir / "func" / f"{sub_dir.name}_{suffix}"
        for sub_dir in find_subjects(fmriprep_dir)
        for suffix in (BOLD_SUFFIX, MASK_SUFFIX, RAW_CONFOUNDS_SUFFIX)
    ]
    atlas_dir = Path(config["paths"]["atlases"])
    atlas_files = sorted(
        path
        for folder in ATLAS_FOLDERS
        for path in (atlas_dir / folder).rglob("*")
        if path.is_file() and not path.name.startswith(".")
    )
    behaviour = Path(config["subjects"]["behaviour_csv"])
    sheet = Path(config["subjects"]["source_xlsx"])
    return pd.concat(
        [
            manifest_rows("fmriprep", fmriprep_dir, fmriprep_files),
            manifest_rows("atlases", atlas_dir, atlas_files),
            manifest_rows("behaviour", behaviour.parent, [behaviour]),
            manifest_rows("participants", sheet.parent, [sheet]),
        ],
        ignore_index=True,
    )


def run(config: dict, check: bool) -> int:
    current = build_manifest(config)
    if not check:
        current.to_csv(MANIFEST_PATH, sep="\t", index=False)
        print(f"wrote {MANIFEST_PATH} ({len(current)} files)")
        return 0
    diff = compare_manifests(pd.read_csv(MANIFEST_PATH, sep="\t"), current)
    if diff.empty:
        print(f"all {len(current)} input files match {MANIFEST_PATH.name}")
        return 0
    print(diff.to_string(index=False))
    return 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="compare, do not write")
    args = parser.parse_args()
    sys.exit(run(load_config(), args.check))


if __name__ == "__main__":
    main()
