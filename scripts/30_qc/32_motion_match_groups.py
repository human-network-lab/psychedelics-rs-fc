"""
Between-group motion check and motion matching (preregistration §4.1,
"Motion QC" item 2).

Welch's t-test comparing mean FD between users and non-users. If significant,
iteratively excludes the highest-motion participant from the higher-motion
group until the groups are matched (no longer significantly different in
mean FD). The matched sample is written for reference
(`motion_matched_sample.tsv`, packed by `make deposit`); the primary analysis
uses the registered cohort of docs/decisions/011, and the between-group test
is reported in Table 1.

Depends on 30_motion_summary.py (mean FD) and config/participants.tsv (group
labels) having already been produced. Subjects in config.yaml's
subjects.exclude are dropped before computing anything (see
docs/decisions/009) — this runs on top of, not instead of, the motion
matching below.

Usage
-----
    python 32_motion_match_groups.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.qc import motion_match_groups, welch_ttest_by_group


def run(config: dict) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    qc_dir = outputs_dir / "qc"
    alpha = config["statistics"]["alpha"]

    participants_path = Path(config["subjects"]["file"])
    motion_summary_path = qc_dir / "motion_summary.tsv"
    if not participants_path.exists():
        sys.exit(
            f"{participants_path} not found — run 01_make_participants_tsv.py first"
        )
    if not motion_summary_path.exists():
        sys.exit(f"{motion_summary_path} not found — run 30_motion_summary.py first")

    participants = pd.read_csv(participants_path, sep="\t", index_col="sub")
    motion_summary = pd.read_csv(motion_summary_path, sep="\t", index_col="sub")

    merged = participants.join(motion_summary, how="inner")
    missing = set(participants.index) ^ set(motion_summary.index)
    if missing:
        print(
            f"[WARN] subjects present in only one of participants/motion_summary: {sorted(missing)}"
        )

    excluded_subs = set(config["subjects"]["exclude"])
    merged = merged.drop(index=excluded_subs, errors="ignore")
    if excluded_subs:
        print(
            f"Excluding {len(excluded_subs)} subject(s) per config subjects.exclude: {sorted(excluded_subs)}"
        )
    over_threshold = merged.index[merged["excluded"]].tolist()
    merged = merged.drop(index=over_threshold)
    if over_threshold:
        print(
            f"Excluding {len(over_threshold)} subject(s) with >30% flagged volumes: {over_threshold}"
        )

    mean_fd = merged["mean_fd"]
    groups = merged["group"]

    initial = welch_ttest_by_group(mean_fd, groups)
    print(
        f"Full sample (n={len(merged)}): {initial['group_a']} mean FD={initial['mean_a']:.4f}, "
        f"{initial['group_b']} mean FD={initial['mean_b']:.4f}, "
        f"Welch's t({initial['dof']:.1f})={initial['t']:.3f}, p={initial['p']:.4f}"
    )

    remaining, log = motion_match_groups(mean_fd, groups, alpha=alpha)
    n_dropped = len(merged) - len(remaining)

    log_path = qc_dir / "motion_match_log.tsv"
    log.to_csv(log_path, sep="\t", index=False)

    matched_sample = merged.loc[remaining, ["group"]].sort_index()
    matched_path = qc_dir / "motion_matched_sample.tsv"
    matched_sample.to_csv(matched_path, sep="\t")

    print(f"wrote {log_path}")
    print(f"wrote {matched_path}")

    if n_dropped == 0:
        print(f"Groups already motion-matched at alpha={alpha} — no exclusions needed.")
    else:
        final = welch_ttest_by_group(mean_fd.loc[remaining], groups.loc[remaining])
        dropped_subs = sorted(set(merged.index) - set(remaining))
        print(
            f"Dropped {n_dropped} subject(s) to reach motion-matched sample (n={len(remaining)}): "
            f"{dropped_subs}"
        )
        print(
            f"Motion-matched sample: {final['group_a']} mean FD={final['mean_a']:.4f}, "
            f"{final['group_b']} mean FD={final['mean_b']:.4f}, "
            f"Welch's t({final['dof']:.1f})={final['t']:.3f}, p={final['p']:.4f}"
        )


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
