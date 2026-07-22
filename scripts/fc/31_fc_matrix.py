"""
Compute per-subject FC matrices (preregistration §4.3).

Pearson correlation matrix over the primary parcellation's (Schaefer 200,
17-network) parcel timeseries from 30_parcel_timeseries.py, Fisher-z
transformed. Diagonal is NaN (self-connections excluded).

Usage
-----
    python 31_fc_matrix.py                  # all subjects
    python 31_fc_matrix.py --subject sub-01  # single subject
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.fc import compute_fc_matrix
from psychedelics_rs_fc.io import make_filename
from psychedelics_rs_fc.parcellation import load_schaefer_atlas


def find_subjects(fmriprep_dir: Path, subject: str | None) -> list[Path]:
    if subject:
        return [fmriprep_dir / subject]
    return sorted(p for p in fmriprep_dir.iterdir() if p.is_dir() and p.name.startswith("sub-"))


def run(config: dict, subject: str | None) -> None:
    fmriprep_dir = Path(config["paths"]["fmriprep"])
    outputs_dir = Path(config["paths"]["outputs"])

    timeseries_dir = outputs_dir / "timeseries"
    fc_dir = outputs_dir / "fc"
    fc_dir.mkdir(parents=True, exist_ok=True)

    atlas_name = load_schaefer_atlas(
        n_rois=config["parcellation"]["n_parcels_primary"], yeo_networks=17
    ).name

    for sub_dir in find_subjects(fmriprep_dir, subject):
        sub_id = sub_dir.name
        timeseries_path = timeseries_dir / make_filename(
            sub=sub_id, atlas=atlas_name, suffix="timeseries"
        )
        if not timeseries_path.exists():
            print(
                f"[WARN] {timeseries_path} not found — skipping {sub_id} "
                "(run 30 first, or subject was excluded)"
            )
            continue

        timeseries = pd.read_csv(timeseries_path, sep="\t")
        fc_matrix = compute_fc_matrix(timeseries)

        out_path = fc_dir / make_filename(
            sub=sub_id, atlas=atlas_name, metric="pearson", suffix="fc"
        )
        fc_matrix.to_csv(out_path, sep="\t")
        print(f"{sub_id}: wrote {out_path} {fc_matrix.shape}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--subject", metavar="sub-XX", help="Process a single subject only")
    args = parser.parse_args()

    run(load_config(), args.subject)


if __name__ == "__main__":
    main()
