"""
Trim fMRIPrep output to files needed for resting-state FC analysis.

Keeps per subject:
  func/  *_task-rest_space-MNI152NLin2009cAsym_desc-preproc_bold.{nii.gz,json}
         *_task-rest_space-MNI152NLin2009cAsym_desc-brain_mask.{nii.gz,json}
         *_task-rest_desc-confounds_timeseries.{tsv,json}

Removes per subject:
  anat/, fmap/, figures/, log/  (entire folders)
  func/  everything else (task-faces runs, T1w-space, boldref, transforms)

Usage
-----
    # Preview what would be removed (no files touched):
    python 00_trim_fmriprep_output.py /path/to/fmriprep_output

    # Actually remove:
    python 00_trim_fmriprep_output.py /path/to/fmriprep_output --execute

    # Single subject only:
    python 00_trim_fmriprep_output.py /path/to/fmriprep_output --subject sub-01 --execute
"""

import argparse
import re
import sys
from pathlib import Path

KEEP_FUNC_PATTERNS = [
    re.compile(
        r".*_task-rest_space-MNI152NLin2009cAsym_desc-preproc_bold\.(nii\.gz|json)$"
    ),
    re.compile(
        r".*_task-rest_space-MNI152NLin2009cAsym_desc-brain_mask\.(nii\.gz|json)$"
    ),
    re.compile(r".*_task-rest_desc-confounds_timeseries\.(tsv|json)$"),
]

REMOVE_DIRS = {"anat", "fmap", "figures", "log"}


def should_keep(path: Path) -> bool:
    return any(p.match(path.name) for p in KEEP_FUNC_PATTERNS)


def collect_removals(subject_dir: Path) -> list[Path]:
    to_remove = []

    for child in subject_dir.iterdir():
        if child.name in REMOVE_DIRS:
            to_remove.append(child)
        elif child.name == "func":
            for f in child.iterdir():
                if not should_keep(f):
                    to_remove.append(f)

    return sorted(to_remove)


def remove(path: Path) -> None:
    if path.is_dir():
        import shutil

        shutil.rmtree(path)
    else:
        path.unlink()


def run(fmriprep_dir: Path, subject: str | None, execute: bool) -> None:
    subjects = (
        [fmriprep_dir / subject]
        if subject
        else sorted(
            p
            for p in fmriprep_dir.iterdir()
            if p.is_dir() and p.name.startswith("sub-")
        )
    )

    total_removals = 0

    for sub_dir in subjects:
        if not sub_dir.exists():
            print(f"[WARN] {sub_dir} not found — skipping")
            continue

        removals = collect_removals(sub_dir)

        if not removals:
            print(f"{sub_dir.name}: nothing to remove")
            continue

        print(f"\n{sub_dir.name}: {len(removals)} item(s) to remove")
        for path in removals:
            rel = path.relative_to(fmriprep_dir)
            tag = "[DIR] " if path.is_dir() else "      "
            print(f"  {tag}{rel}")

        if execute:
            for path in removals:
                remove(path)
            print("  -> done")

        total_removals += len(removals)

    print(f"\nTotal: {total_removals} item(s)")
    if not execute:
        print("Dry-run — no files changed. Add --execute to delete.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "fmriprep_dir",
        type=Path,
        help="Root fMRIPrep output directory (contains sub-* folders)",
    )
    parser.add_argument(
        "--subject", metavar="sub-XX", help="Process a single subject only"
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually remove files (default: dry-run)",
    )
    args = parser.parse_args()

    if not args.fmriprep_dir.is_dir():
        sys.exit(f"Error: {args.fmriprep_dir} is not a directory")

    run(args.fmriprep_dir, args.subject, args.execute)


if __name__ == "__main__":
    main()
