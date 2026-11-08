"""
Derived-data deposit: the output files behind the article, packed for upload.

Copies the participant-level connectivity (parcel and seed matrices) and every
group-level table and map of the primary analysis, plus the tables of the
sensitivity variants, into one folder with the layout of this repository;
writes MANIFEST.tsv (size and SHA-256 of each file) and README.md, and packs
the folder into a zip archive with fixed entry times. Nothing is uploaded.

Files that state each participant's group, age or sex are left out unless
--with-participants is given; with them, manuscript/make_numbers.py and
manuscript/supplement/make_tables.py rebuild every number of the article from
the deposit alone.

Inputs:
    outputs/, outputs_*/, config/participants.tsv, config/variants/*.yaml,
    manuscript/main.tex (title)

Outputs:
    deposit/psychedelics-rs-fc_derivatives/ and its .zip (not committed)

Usage
-----
    python 70_build_deposit.py                      # without per-participant group, age, sex
    python 70_build_deposit.py --with-participants  # complete: rebuilds the article's numbers
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.deposit import (
    PRIMARY,
    VARIANT_PREFIX,
    copy_files,
    select_files,
    write_zip,
)
from psychedelics_rs_fc.provenance import git_state
from psychedelics_rs_fc.report import repo_root

NAME = "psychedelics-rs-fc_derivatives"
REPOSITORY = "https://github.com/human-network-lab/psychedelics-rs-fc"


def variant_note(root: Path, folder: str) -> str:
    """First comment lines of the variant's config, without the run command."""
    config = (
        root / "config" / "variants" / f"{folder.removeprefix(VARIANT_PREFIX)}.yaml"
    )
    if not config.is_file():
        return "sensitivity variant"
    lines = []
    for line in config.read_text().splitlines():
        if not line.startswith("#"):
            break
        if not line.startswith("# Run:"):
            lines.append(line.lstrip("# ").strip())
    return " ".join(lines)


def readme(root: Path, manifest, with_participants: bool) -> str:
    title = re.search(
        r"\\title\{(.+?)\}", (root / "manuscript" / "main.tex").read_text()
    )
    git = git_state(root)
    commit = git["commit"] + (" (with uncommitted changes)" if git["dirty"] else "")
    n_matrices = sum(manifest["path"].str.startswith(f"{PRIMARY}/fc/sub-"))
    variants = sorted(set(manifest["source"]) - {PRIMARY, "config"})
    megabytes = manifest["bytes"].sum() / 1e6
    lines = [
        f"# Derived data: {title.group(1) if title else 'psychedelics-rs-fc'}",
        "",
        f"Output files of the analysis code at {REPOSITORY},",
        f"packed by `make deposit` at commit {commit}.",
        f"{len(manifest)} files, {megabytes:.0f} MB. MANIFEST.tsv lists the size and",
        "SHA-256 checksum of each file.",
        "",
        "## Layout",
        "",
        "The folders keep the layout of the analysis repository, so its scripts read",
        "the deposit as they read the repository.",
        "",
        f"- `{PRIMARY}/`: primary analysis. `fc/` holds one parcel-by-parcel matrix",
        f"  per participant ({n_matrices} participants; Fisher-z Pearson correlation,",
        "  diagonal empty); `seed_fc/` the Fisher-z correlation of each seed with",
        "  every target region; `confirmatory/` and `exploratory/` the values each",
        "  test used (`*_values.tsv`, one row per participant) and the test results",
        "  (`*_stats.tsv`), with the whole-brain group maps of H3 and their brain",
        "  mask; `qc/` the head-motion and QC-FC tables; `reporting/` the sample",
        "  table, power and motion-rule path; `provenance.json` the commit and",
        "  package versions of the stages it records.",
    ]
    lines += [
        f"- `{folder}/`: {variant_note(root, folder)} Tables only."
        for folder in variants
    ]
    if with_participants:
        lines.append(
            "- `config/participants.tsv`: group, age and sex of each participant."
        )
    lines += [
        "",
        "## Names",
        "",
        "File names carry BIDS-style entities (`sub`, `task`, `atlas`, `seed`,",
        "`metric`, `desc`). Participant labels have three digits in file names",
        "(`sub-001`) and two in tables (`sub-01`); the number is the same.",
        "",
        "## Not included",
        "",
        "Images and time series of single participants (denoised BOLD, parcel and",
        "seed time series, voxel-wise seed maps) and the logs of the runs.",
    ]
    if with_participants:
        lines += [
            "",
            "## Rebuilding the numbers of the article",
            "",
            "```",
            f"git clone {REPOSITORY}",
            f"cd psychedelics-rs-fc && git checkout {git['commit']}",
            f"python manuscript/make_numbers.py /path/to/{NAME}",
            f"python manuscript/supplement/make_tables.py /path/to/{NAME}",
            "```",
        ]
    else:
        lines += [
            "",
            "Group, age and sex of each participant are not in this version of the",
            "deposit (`config/participants.tsv`, `qc/motion_matched_sample.tsv`).",
        ]
    return "\n".join(lines) + "\n"


def run(out_root: Path, with_participants: bool) -> None:
    root = repo_root()
    out_dir = out_root / NAME
    zip_path = out_root / f"{NAME}.zip"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    zip_path.unlink(missing_ok=True)
    files = select_files(root, with_participants)
    manifest = copy_files(root, files, out_dir)
    (out_dir / "README.md").write_text(readme(root, manifest, with_participants))
    manifest.to_csv(out_dir / "MANIFEST.tsv", sep="\t", index=False)
    write_zip(out_dir, zip_path)
    print(f"wrote {out_dir} and {zip_path.name}")
    print(
        manifest.groupby("source")["bytes"]
        .agg(files="size", MB=lambda b: round(b.sum() / 1e6, 1))
        .to_string()
    )
    print(f"archive: {zip_path.stat().st_size / 1e6:.1f} MB")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=repo_root() / "deposit")
    parser.add_argument(
        "--with-participants",
        action="store_true",
        help="include group, age and sex of each participant",
    )
    args = parser.parse_args()
    run(args.out, args.with_participants)


if __name__ == "__main__":
    main()
