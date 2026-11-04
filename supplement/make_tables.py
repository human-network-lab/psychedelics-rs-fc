"""Write the SI table bodies (supplement/tables/*.tex) from the analysis outputs.

Usage: python supplement/make_tables.py ../psychedelics-rs-fc  (`make si-tables`)

Reads only files under the analysis repository's outputs*/ and config/ folders,
so every number in the SI tables comes from there. Standard library only.
"""

import csv
import sys
from pathlib import Path
from statistics import mean, stdev

OUT_DIR = Path(__file__).parent / "tables"

# FD threshold -> outputs folder of the analysis repository (decision 011)
MOTION_PATH = [("0.5", "outputs_n67"), ("0.3", "outputs"), ("0.2", "outputs_fd02")]


def read_tsv(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def fmt_p(p: float) -> str:
    return "$< 0.001$" if p < 0.0005 else f"{p:.3f}"  # as rounded in the tables


def num(x: float, digits: int = 2) -> str:
    """Fixed decimals, with a typographic minus."""
    return f"{x:.{digits}f}".replace("-", "$-$")


CONF = Path("outputs") / "confirmatory"
# (row label, stats file under outputs/confirmatory, outcome); dagger = one-tailed
CONFIRMATORY = [
    ("H1a within-DN\\_A", "h1_within_dmn/group_desc-h1a_stats.tsv", "h1a"),
    ("H1b mPFC--PCC", "h1_within_dmn/group_desc-h1b_stats.tsv", "h1b"),
    ("H2a DMN--CON", "h2_dmn_between/group_desc-h2a_stats.tsv", "h2a"),
    ("H2b DMN--SN", "h2_dmn_between/group_desc-h2b_stats.tsv", "h2b"),
    *(
        (f"H3 {seed}", f"h3_seed_emotional/group_seed-{seed}_desc-roi_stats.tsv", seed)
        for seed in ("amygdala", "dACC", "DLPFC", "mPFC", "PCC")
    ),
    ("H4a caudate--SMN\\_B$^\\dagger$", "h4_subcortical/group_seed-caudate_desc-smnb_stats.tsv", "h4a"),
    ("H4b putamen--SMN\\_B$^\\dagger$", "h4_subcortical/group_seed-putamen_desc-smnb_stats.tsv", "h4b"),
    ("H4c thalamus--SMN\\_B", "h4_subcortical/group_seed-thalamus_desc-smnb_stats.tsv", "h4c"),
]
ALTERNATIVE = [
    ("H2a DMN--CON", "h2_dmn_between/group_desc-h2collapse_stats.tsv", "h2acollapse"),
    ("H2b DMN--SN", "h2_dmn_between/group_desc-h2collapse_stats.tsv", "h2bcollapse"),
    *(
        (f"H3 {seed}", "h3_seed_emotional/group_desc-h3overlap_stats.tsv", f"{seed}overlap")
        for seed in ("amygdala", "dACC", "DLPFC", "mPFC", "PCC")
    ),
    ("H4a caudate--SMN\\_B", "h4_subcortical/group_desc-h4twotailed_stats.tsv", "h4a"),
    ("H4b putamen--SMN\\_B", "h4_subcortical/group_desc-h4twotailed_stats.tsv", "h4b"),
    ("H4c thalamus--SMN\\_B", "h4_subcortical/group_desc-h4twotailed_stats.tsv", "h4c"),
]
ALTERNATIVE_HEADINGS = {
    "h2acollapse": "H2, 7-network families of the 17-network names",
    "amygdalaoverlap": "H3, shared voxels kept in seed and target",
    "h4a": "H4, all tests two-tailed",
}
BF_SCALES = ("0.3", "0.5", "0.7071", "1")


def stats_row(analysis: Path, path: str, outcome: str) -> dict:
    rows = [r for r in read_tsv(analysis / CONF / path) if r["outcome"] == outcome]
    if len(rows) != 1:
        raise ValueError(f"{path}: expected one row for {outcome!r}, found {len(rows)}")
    return {k: (float(v) if k not in ("outcome", "alternative") else v) for k, v in rows[0].items()}


def test_cells(r: dict) -> list[str]:
    """Group means, d [CI], t, p, p FDR, permutation p."""
    return [
        num(r["mean_users"], 3),
        num(r["mean_nonusers"], 3),
        f"{num(r['cohens_d'])} [{num(r['d_ci_low'])}, {num(r['d_ci_high'])}]",
        num(r["ancova_t"]),
        fmt_p(r["ancova_p"]),
        fmt_p(r["ancova_p_fdr"]),
        fmt_p(r["perm_p"]),
    ]


def family_gap(label: str, previous: str | None) -> bool:
    return previous is not None and label.split()[0][:2] != previous.split()[0][:2]


def confirmatory_table(analysis: Path) -> str:
    lines, previous = [], None
    for label, path, outcome in CONFIRMATORY:
        r = stats_row(analysis, path, outcome)
        if family_gap(label, previous):
            lines.append("\\addlinespace")
        bf01 = [num(1 / r[f"bf10_r{s}"]) for s in BF_SCALES]
        lines.append(" & ".join([label, *test_cells(r), *bf01, fmt_p(r["tost_p"])]) + r" \\")
        previous = label
    return "\n".join(lines) + "\n\\bottomrule\n"


def alternative_table(analysis: Path) -> str:
    lines = []
    for label, path, outcome in ALTERNATIVE:
        r = stats_row(analysis, path, outcome)
        if outcome in ALTERNATIVE_HEADINGS:
            if lines:
                lines.append("\\addlinespace")
            lines.append(f"\\multicolumn{{10}}{{@{{}}l}}{{\\textit{{{ALTERNATIVE_HEADINGS[outcome]}}}}} \\\\")
        bf01 = num(1 / r["bf10_r0.7071"])
        lines.append(" & ".join([label, *test_cells(r), bf01, fmt_p(r["tost_p"])]) + r" \\")
    return "\n".join(lines) + "\n\\bottomrule\n"


def motion_table(analysis: Path) -> str:
    groups = {r["sub"]: r["group"] for r in read_tsv(analysis / "config" / "participants.tsv")}
    rows = []
    for fd, folder in MOTION_PATH:
        qc = analysis / folder / "qc"
        motion = read_tsv(qc / "motion_summary.tsv")
        retained = [r for r in motion if r["excluded"] == "False"]
        n_excluded = len(motion) - len(retained)
        flagged = {
            g: [int(r["n_flagged"]) for r in retained if groups[r["sub"]] == g]
            for g in ("users", "nonusers")
        }
        pct = 100 * mean(float(r["pct_flagged"]) for r in retained)
        qcfc = read_tsv(qc / "qcfc_summary.tsv")[0]
        welch = read_tsv(qc / "motion_match_log.tsv")[0]
        rows.append(
            " & ".join(
                [
                    fd,
                    f"{len(retained)} ({len(flagged['users'])} / {len(flagged['nonusers'])})",
                    str(n_excluded),
                    *(f"{mean(v):.1f} ({stdev(v):.1f})" for v in flagged.values()),
                    f"{pct:.1f}",
                    f"{float(qcfc['mean_fc_fd_rho']):.2f}",
                    fmt_p(float(qcfc["mean_fc_fd_p"])),
                    f"{100 * float(qcfc['frac_significant']):.1f}",
                    f"${float(qcfc['distance_r']):.3f}$",
                    fmt_p(float(qcfc["distance_p"])),
                    f"{float(welch['p']):.2f}",
                ]
            )
            + r" \\"
        )
    return "\n".join(rows) + "\n\\bottomrule\n"  # inside the file: \input cannot precede a rule


def main() -> None:
    analysis = Path(sys.argv[1] if len(sys.argv) > 1 else "../psychedelics-rs-fc")
    OUT_DIR.mkdir(exist_ok=True)
    tables = {
        "motion": motion_table,
        "confirmatory": confirmatory_table,
        "alternative": alternative_table,
    }
    for name, build in tables.items():
        (OUT_DIR / f"{name}.tex").write_text(
            f"% Generated by supplement/make_tables.py from {analysis.name}/outputs*; do not edit.\n"
            + build(analysis)
        )
        print(f"supplement/tables/{name}.tex")


if __name__ == "__main__":
    main()
