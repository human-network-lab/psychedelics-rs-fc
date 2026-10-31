"""
Extract parcel-mean BOLD timeseries per subject (preregistration §4.2-4.3).

Uses the primary parcellation (Schaefer 200, 17-network Yeo labels) applied
to each subject's cleaned (confound-regressed + bandpass-filtered) BOLD from
11_scrub_and_bandpass.py. Subjects excluded by 11 (>30% flagged volumes) have
no cleaned BOLD and are skipped. ``--n-parcels 400`` runs the Schaefer 400
robustness parcellation (§4.2) instead.

Usage
-----
    python 20_parcel_timeseries.py                  # all subjects
    python 20_parcel_timeseries.py --subject sub-01  # single subject
    python 20_parcel_timeseries.py --n-parcels 400   # robustness atlas
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.parcellation import extract_parcel_timeseries, load_schaefer_atlas


def find_subjects(fmriprep_dir: Path, subject: str | None) -> list[Path]:
    if subject:
        return [fmriprep_dir / subject]
    return sorted(p for p in fmriprep_dir.iterdir() if p.is_dir() and p.name.startswith("sub-"))


def run(config: dict, subject: str | None, n_parcels: int | None = None) -> None:
    fmriprep_dir = Path(config["paths"]["fmriprep"])
    outputs_dir = Path(config["paths"]["outputs"])

    cleaned_dir = outputs_dir / "cleaned"
    timeseries_dir = outputs_dir / "timeseries"
    timeseries_dir.mkdir(parents=True, exist_ok=True)

    atlas = load_schaefer_atlas(
        n_rois=n_parcels or config["parcellation"]["n_parcels_primary"], yeo_networks=17
    )

    for sub_dir in find_subjects(fmriprep_dir, subject):
        sub_id = sub_dir.name
        cleaned_bold_path = cleaned_dir / make_filename(
            sub=sub_id, desc="cleaned", suffix="bold", ext="nii.gz"
        )
        if not cleaned_bold_path.exists():
            print(
                f"[WARN] {cleaned_bold_path} not found — skipping {sub_id} "
                "(run 11 first, or subject was excluded)"
            )
            continue

        timeseries = extract_parcel_timeseries(cleaned_bold_path, atlas)

        out_path = timeseries_dir / make_filename(sub=sub_id, atlas=atlas.name, suffix="timeseries")
        timeseries.to_csv(out_path, sep="\t", index=False)
        print(f"{sub_id}: wrote {out_path} {timeseries.shape}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--subject", metavar="sub-XX", help="Process a single subject only")
    parser.add_argument(
        "--n-parcels", type=int, help="Schaefer parcel count (default: primary from config)"
    )
    args = parser.parse_args()

    run(load_config(), args.subject, args.n_parcels)


if __name__ == "__main__":
    main()
