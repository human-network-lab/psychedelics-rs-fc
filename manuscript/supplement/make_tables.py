"""Write the table bodies (supplement/tables/*.tex, tables/*.tex) from the analysis outputs.

Usage: python supplement/make_tables.py ..  (`make si-tables`)

The SI tables go to supplement/tables/, Tables 1 and 2 of the main text to
tables/.

Reads only files under the analysis repository's outputs*/ and config/ folders,
so every number in the SI tables comes from there. Standard library only.
"""

import csv
import sys
from pathlib import Path
from statistics import mean, stdev, variance

OUT_DIR = Path(__file__).parent / "tables"
MAIN_DIR = Path(__file__).parents[1] / "tables"

# FD threshold -> outputs folder of the analysis repository (decision 011)
MOTION_PATH = [("0.5", "outputs_n67"), ("0.3", "outputs"), ("0.2", "outputs_fd02")]


def read_tsv(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def fmt_p(p: float) -> str:
    return "$< 0.001$" if p < 0.0005 else f"{p:.3f}"  # as rounded in the tables


def num(x: float, digits: int = 2) -> str:
    """Fixed decimals, with a typographic minus (none for a value that rounds to 0)."""
    text = f"{x:.{digits}f}"
    if float(text) == 0:
        text = text.lstrip("-")
    return text.replace("-", "$-$")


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


H3_SEEDS = ("amygdala", "dACC", "DLPFC", "mPFC", "PCC")
H3_TARGETS = ("ACC", "FMC", "frontalpole", "MFG", "fusiform", "parahippocampal", "amygdala")
# Harvard-Oxford label (25%, cortical / subcortical) at each whole-brain peak,
# looked up with nilearn on 2026-11-04; same as docs/analysis_log.md (2026-10-30).
PEAK_LOCATION = {
    "amygdala": "right white matter",
    "dACC": "left white matter / inferior temporal gyrus, posterior",
    "DLPFC": "right white matter",
    "mPFC": "left temporal occipital fusiform cortex",
    "PCC": "left white matter",
}


def primary_cohort(analysis: Path) -> dict[str, str]:
    """Retained participants of the primary analysis -> group."""
    groups = {r["sub"]: r["group"] for r in read_tsv(analysis / "config" / "participants.tsv")}
    motion = read_tsv(analysis / "outputs" / "qc" / "motion_summary.tsv")
    return {r["sub"]: groups[r["sub"]] for r in motion if r["excluded"] == "False"}


def pooled_d(users: list[float], nonusers: list[float]) -> float:
    """Cohen's d as in notebook 05 (users - non-users, pooled SD)."""
    nu, nn = len(users), len(nonusers)
    pooled = ((nu - 1) * variance(users) + (nn - 1) * variance(nonusers)) / (nu + nn - 2)
    return (mean(users) - mean(nonusers)) / pooled**0.5


def h3_target_d(analysis: Path) -> dict[str, dict[str, float | None]]:
    """Unadjusted Cohen's d per seed and target (None: the seed's own region)."""
    cohort = primary_cohort(analysis)
    effects = {}
    for seed in H3_SEEDS:
        z = {t: {"users": [], "nonusers": []} for t in H3_TARGETS}
        for sub, group in cohort.items():
            name = f"sub-{int(sub[4:]):03d}_task-rest_seed-{seed}_atlas-schaefer200-17networks_metric-pearson_seedfc.tsv"
            for r in read_tsv(analysis / "outputs" / "seed_fc" / name):
                if r["target_set"] == "harvardoxford-exclusive" and r["target"] in z:
                    z[r["target"]][group].append(float(r["z"]))
        effects[seed] = {t: pooled_d(v["users"], v["nonusers"]) if v["users"] else None for t, v in z.items()}
    return effects


def h3targets_table(analysis: Path) -> str:
    lines = []
    for seed, effects in h3_target_d(analysis).items():
        cells = [num(d) if d is not None else "--" for d in effects.values()]
        lines.append(" & ".join([seed, *cells]) + r" \\")
    return "\n".join(lines) + "\n\\bottomrule\n"


def wholebrain_table(analysis: Path) -> str:
    path = CONF / "h3_seed_emotional" / "wholebrain" / "group_desc-wholebrain_summary.tsv"
    rows = {r["seed"]: r for r in read_tsv(analysis / path)}
    lines = []
    for seed in H3_SEEDS:
        r = rows[seed]
        xyz = ", ".join(num(float(r[f"peak_{c}"]), 0) for c in "xyz")
        lines.append(
            " & ".join(
                [
                    seed,
                    f"{float(r['min_p_fwe_tfce']):.2f}",
                    r["n_voxels_p_fwe_below_05"],
                    num(float(r["peak_t"])),
                    xyz,
                    PEAK_LOCATION[seed],
                ]
            )
            + r" \\"
        )
    return "\n".join(lines) + "\n\\bottomrule\n"


def stats_file_row(path: Path, outcome: str) -> dict:
    """One row of a group-comparison stats file, numbers as floats."""
    rows = [r for r in read_tsv(path) if r["outcome"] == outcome]
    if len(rows) != 1:
        raise ValueError(f"{path}: expected one row for {outcome!r}, found {len(rows)}")
    return {k: (float(v) if k not in ("outcome", "alternative") else v) for k, v in rows[0].items()}


def group_rows(sections: list[tuple[str | None, list[tuple[str, Path, str]]]], ncol: int) -> str:
    """Rows of test_cells + BF01 (r = sqrt(2)/2) + TOST p, with optional italic headings."""
    lines = []
    for heading, rows in sections:
        if heading:
            if lines:
                lines.append("\\addlinespace")
            lines.append(f"\\multicolumn{{{ncol}}}{{@{{}}l}}{{\\textit{{{heading}}}}} \\\\")
        for label, path, outcome in rows:
            r = stats_file_row(path, outcome)
            bf01 = num(1 / r["bf10_r0.7071"])
            lines.append(" & ".join([label, *test_cells(r), bf01, fmt_p(r["tost_p"])]) + r" \\")
    return "\n".join(lines) + "\n\\bottomrule\n"


# Sensitivity variants of the confirmatory tests: column -> (outputs folder, subfolder
# under confirmatory/ or None for the primary layout). Atlas variants cover H3-H4 only.
VARIANTS = [
    ("primary", "outputs", None),
    ("meditation", "outputs", "sensitivity_meditation"),
    ("n67", "outputs_n67", None),
    ("n62fd05", "outputs_fd05", None),
    ("n62fd03", "outputs_fd03", None),
    ("nosdc", "outputs_nosdc", None),
    ("schaefer400", "outputs", "robustness/schaefer400-17networks"),
    ("power264", "outputs", "robustness/power264"),
]
MEDITATION_FILE = {"h1": "h1meditation", "h2": "h2meditation", "h3": "h3meditation", "h4": "h4meditation"}


def variant_path(analysis: Path, folder: str, sub: str | None, path: str) -> Path | None:
    family = path.split("/")[0]  # e.g. h3_seed_emotional
    if sub is None:
        return analysis / folder / "confirmatory" / path
    if sub == "sensitivity_meditation":
        key = family.split("_")[0]
        return analysis / folder / "confirmatory" / sub / f"group_desc-{MEDITATION_FILE[key]}_stats.tsv"
    if family.startswith(("h3", "h4")):
        name = path.split("/")[1]
        return analysis / folder / "confirmatory" / family / sub / name
    return None


def sensitivity_table(analysis: Path) -> str:
    lines, previous = [], None
    for label, path, outcome in CONFIRMATORY:
        if family_gap(label, previous):
            lines.append("\\addlinespace")
        cells = []
        for _, folder, sub in VARIANTS:
            file = variant_path(analysis, folder, sub, path)
            if file is None:
                cells.append("--")
                continue
            p = stats_file_row(file, outcome)["ancova_p_fdr"]
            cells.append(f"\\textbf{{{fmt_p(p)}}}" if p < 0.05 else fmt_p(p))
        lines.append(" & ".join([label, *cells]) + r" \\")
        previous = label
    return "\n".join(lines) + "\n\\bottomrule\n"


def atlases_table(analysis: Path) -> str:
    sections = []
    for heading, sub in (("Schaefer 400 (17 networks)", "schaefer400-17networks"), ("Power 264", "power264")):
        rows = [
            (label, analysis / CONF / path.split("/")[0] / "robustness" / sub / path.split("/")[1], outcome)
            for label, path, outcome in CONFIRMATORY
            if label.startswith(("H3", "H4"))
        ]
        sections.append((heading, rows))
    return group_rows(sections, 10)


# Influential observations (registered check, script 46): internally studentised
# ANCOVA residuals, recomputed here with the design of stats.build_design_matrix.
INFLUENTIAL_VALUES = {
    "h1": "h1_within_dmn/group_desc-h1_values.tsv",
    "h2": "h2_dmn_between/group_desc-h2_values.tsv",
    "h3": "h3_seed_emotional/group_desc-h3_values.tsv",
    "h4": "h4_subcortical/group_desc-h4_values.tsv",
}


def _solve_inverse(a: list[list[float]]) -> list[list[float]]:
    n = len(a)
    m = [row[:] + [float(i == j) for j in range(n)] for i, row in enumerate(a)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[piv] = m[piv], m[c]
        d = m[c][c]
        m[c] = [v / d for v in m[c]]
        for r in range(n):
            if r != c and m[r][c]:
                f = m[r][c]
                m[r] = [vr - f * vc for vr, vc in zip(m[r], m[c])]
    return [row[n:] for row in m]


def studentised_residuals(y: list[float], x: list[list[float]]) -> list[float]:
    n, k = len(x), len(x[0])
    xtx = [[sum(x[i][a] * x[i][b] for i in range(n)) for b in range(k)] for a in range(k)]
    inv = _solve_inverse(xtx)
    xty = [sum(x[i][a] * y[i] for i in range(n)) for a in range(k)]
    beta = [sum(inv[a][b] * xty[b] for b in range(k)) for a in range(k)]
    resid = [y[i] - sum(x[i][a] * beta[a] for a in range(k)) for i in range(n)]
    s2 = sum(e * e for e in resid) / (n - k)
    hat = [sum(x[i][a] * inv[a][b] * x[i][b] for a in range(k) for b in range(k)) for i in range(n)]
    return [resid[i] / (s2 * (1 - hat[i])) ** 0.5 for i in range(n)]


def influential_rows(analysis: Path) -> list[tuple[str, float, str, int]]:
    """Per confirmatory test: label, largest |residual| (signed), its participant, n flagged."""
    people = {r["sub"]: r for r in read_tsv(analysis / "config" / "participants.tsv")}
    motion = {r["sub"]: r for r in read_tsv(analysis / "outputs" / "qc" / "motion_summary.tsv") if r["excluded"] == "False"}
    infl = {}
    for key in INFLUENTIAL_VALUES:
        for r in read_tsv(analysis / CONF / "sensitivity_influential" / f"group_desc-{key}influential_stats.tsv"):
            infl[r["outcome"]] = r
    rows = []
    for label, path, outcome in CONFIRMATORY:
        key = path.split("_")[0]
        values = [r for r in read_tsv(analysis / CONF / INFLUENTIAL_VALUES[key]) if r["sub"] in motion]
        y = [float(r[outcome]) for r in values]
        x = [
            [
                1.0,
                float(people[r["sub"]]["group"] == "users"),
                float(people[r["sub"]]["age"]),
                float(people[r["sub"]]["sex"] == "M"),
                float(motion[r["sub"]]["mean_fd"]),
            ]
            for r in values
        ]
        z = studentised_residuals(y, x)
        i = max(range(len(z)), key=lambda j: abs(z[j]))
        rows.append((label, z[i], values[i]["sub"], int(float(infl[outcome]["n_influential"]))))
    return rows


def influential_table(analysis: Path) -> str:
    lines, previous = [], None
    for label, z, sub, n_flag in influential_rows(analysis):
        if family_gap(label, previous):
            lines.append("\\addlinespace")
        lines.append(" & ".join([label, num(z), sub, str(n_flag)]) + r" \\")
        previous = label
    return "\n".join(lines) + "\n\\bottomrule\n"


EXPL = Path("outputs") / "exploratory"


def e1e2_table(analysis: Path) -> str:
    e1, e2 = analysis / EXPL / "e1_graph", analysis / EXPL / "e2_participation"
    measures = [("Modularity $Q$", "modularity"), ("Global efficiency", "global_efficiency"),
                ("Mean strength", "mean_strength"), ("Participation (all nodes)", "participation")]
    dmn = [("Participation, DN\\_A", "e2dna"), ("Participation, Default A/B/C", "e2default")]
    sections = []
    for heading, suffix in (("Weighted graph of positive edges (primary)", ""), ("10\\% density", "density10")):
        rows = [(lab, e1 / f"group_desc-e1{suffix}_stats.tsv", f"{o}{suffix}") for lab, o in measures]
        rows += [(lab, e2 / f"group_desc-e2{suffix}_stats.tsv", f"{o}{suffix}") for lab, o in dmn]
        sections.append((heading, rows))
    return group_rows(sections, 10)


def e5_table(analysis: Path) -> str:
    d = analysis / EXPL / "e5_transmodal"
    return group_rows([
        ("Primary outcome", [("Mean of the three pairs", d / "group_desc-e5_stats.tsv", "e5")]),
        ("Pairs (one FDR family)", [
            ("DN\\_A--VIS\\_B", d / "group_desc-e5pairs_stats.tsv", "e5pairdnavisb"),
            ("DN\\_A--SMN\\_B", d / "group_desc-e5pairs_stats.tsv", "e5pairdnasmnb"),
            ("FPN\\_A--SMN\\_B", d / "group_desc-e5pairs_stats.tsv", "e5pairfpnasmnb"),
        ]),
        ("Broad sets (one FDR family)", [
            ("Transmodal $\\times$ unimodal", d / "group_desc-e5broad_stats.tsv", "e5broad"),
            ("Transmodal $\\times$ unimodal + DAN", d / "group_desc-e5broad_stats.tsv", "e5broaddan"),
        ]),
    ], 10)


def e6_table(analysis: Path) -> str:
    d = analysis / EXPL / "e6_thalamic_nuclei"
    return group_rows([
        ("Saranathan et al. (2021), as registered", [
            ("vTHA--SMN\\_B", d / "group_desc-e6saranathan_stats.tsv", "e6vtha"),
            ("dTHA--SMN\\_B", d / "group_desc-e6saranathan_stats.tsv", "e6dtha"),
        ]),
        ("Tian et al. (2020), S3", [
            ("vTHA--SMN\\_B", d / "group_desc-e6tian_stats.tsv", "e6vthatian"),
            ("dTHA--SMN\\_B", d / "group_desc-e6tian_stats.tsv", "e6dthatian"),
        ]),
    ], 10)


FC_LABEL = {"h1a": "H1a within-DN\\_A", "h2a": "H2a DMN--CON", "h2b": "H2b DMN--SN",
            "h4a": "H4a caudate--SMN\\_B", "h4b": "H4b putamen--SMN\\_B", "h4c": "H4c thalamus--SMN\\_B",
            "h1b": "H1b mPFC--PCC", "amygdala": "H3 amygdala", "dACC": "H3 dACC",
            "DLPFC": "H3 DLPFC", "mPFC": "H3 mPFC", "PCC": "H3 PCC", "e5": "E5 mean of three pairs"}
BEHAVIOUR_LABEL = {"lifetime_psychedelics": "Lifetime psychedelic use", "piq_amp": "PIQ AMP",
                   "piq_gap": "PIQ GAP", "meditation_hours": "Lifetime meditation (h)",
                   "pers_pos": "PERS-S positive", "pers_neg": "PERS-S negative"}
# Plan-list and PERS-S families of E3-E4 (analysis repo, decision 016): users, then full sample
EXTENDED = {"plan": ("e3plan", "e4plan"), "pers": ("e3pers", "e4pers")}


def correlation_rows(analysis: Path, sub: str, name: str) -> list[str]:
    lines, previous = [], None
    for r in read_tsv(analysis / EXPL / sub / f"group_desc-{name}_stats.tsv"):
        if previous is not None and r["fc"] != previous:
            lines.append("\\addlinespace")
        lines.append(" & ".join([
            FC_LABEL[r["fc"]] if r["fc"] != previous else "",
            BEHAVIOUR_LABEL[r["behaviour"]],
            num(float(r["rho"])), fmt_p(float(r["p"])), fmt_p(float(r["p_fdr"])),
            num(float(r["partial_rho"])), fmt_p(float(r["partial_p"])), fmt_p(float(r["partial_p_fdr"])),
        ]) + r" \\")
        previous = r["fc"]
    return lines


def correlation_table(analysis: Path, sub: str, name: str) -> str:
    return "\n".join(correlation_rows(analysis, sub, name)) + "\n\\bottomrule\n"


def extended_table(analysis: Path, kind: str) -> str:
    """Users (E3 family) and full sample (E4 family) of one decision-016 analysis."""
    users, full = EXTENDED[kind]
    lines = []
    for heading, sub, name in (("Within users ($N = 32$)", "e3_bb_users", users),
                               ("Full sample ($N = 64$)", "e4_bb_full", full)):
        if lines:
            lines.append("\\addlinespace")
        lines.append(f"\\multicolumn{{8}}{{@{{}}l}}{{\\textit{{{heading}}}}} \\\\")
        lines.extend(correlation_rows(analysis, sub, name))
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


# Main text, Table 1: (label, variable of outputs/reporting/sample_characteristics.tsv,
# decimals); None as variable is a heading row.
SAMPLE_TABLE = [
    ("$N$", "n", 0),
    ("Age, years", "age", 1),
    ("Sex, F / M", "sex", 0),
    ("Mean FD, mm", "mean_fd", 3),
    ("Flagged volumes, $n$", "n_flagged", 1),
    ("Flagged volumes, \\%", "flagged_pct", 1),
    ("Effective degrees of freedom", "dof_eff", 1),
    ("Psychedelic experiences", None, 0),
    ("\\quad lifetime", "lifetime_psychedelics", 1),
    ("\\quad past year", "lastyear_psychedelics", 1),
    ("Meditation, lifetime hours", "meditation_hours", 1),
    ("PIQ AMP", "piq_amp", 2),
    ("PIQ GAP", "piq_gap", 2),
    ("PERS-S positive", "pers_pos", 1),
    ("PERS-S negative", "pers_neg", 1),
]


def sample_cell(r: dict, group: str, digits: int) -> str:
    a, b = r[f"{group}_a"], r[f"{group}_b"]
    if r["summary"] == "count":
        return str(int(float(a)))
    if r["summary"] == "f_m":
        return f"{int(float(a))} / {int(float(b))}"
    if a == "":
        return "---"
    if float(a) == 0 and float(b) == 0:
        return "0"  # psychedelic use of non-users, zero by design
    return f"{num(float(a), digits)} ({num(float(b), digits)})"


def sample_table(analysis: Path) -> str:
    rows = {r["variable"]: r for r in read_tsv(analysis / "outputs" / "reporting" / "sample_characteristics.tsv")}
    lines = []
    for label, variable, digits in SAMPLE_TABLE:
        if variable is None:
            lines.append(f"{label} & & & \\\\")
            continue
        r = rows[variable]
        p = fmt_p(float(r["p"])) if r["p"] else ""
        lines.append(" & ".join([label, sample_cell(r, "users", digits), sample_cell(r, "nonusers", digits), p]) + r" \\")
    return "\n".join(lines) + "\n\\bottomrule\n"


CONFIRMATORY_HEADINGS = {
    "H1": "H1: within-DMN connectivity",
    "H2": "H2: DMN between-network connectivity",
    "H3": "H3: seed-based connectivity of emotional-processing regions",
    "H4": "H4: subcortical--sensorimotor connectivity",
}


def confirmatory_main_table(analysis: Path) -> str:
    """Main text, Table 2: one row per confirmatory test with its tail."""
    lines, previous = [], None
    for label, path, outcome in CONFIRMATORY:
        family = label[:2]
        if family != previous:
            if lines:
                lines.append("\\addlinespace")
            lines.append(f"\\multicolumn{{10}}{{@{{}}l}}{{\\textit{{{CONFIRMATORY_HEADINGS[family]}}}}} \\\\")
        r = stats_row(analysis, path, outcome)
        p_fdr = fmt_p(r["ancova_p_fdr"])
        lines.append(" & ".join([
            label.replace("$^\\dagger$", ""),
            "one" if r["alternative"] == "greater" else "two",
            num(r["mean_users"], 3),
            num(r["mean_nonusers"], 3),
            f"{num(r['cohens_d'])} [{num(r['d_ci_low'])}, {num(r['d_ci_high'])}]",
            fmt_p(r["ancova_p"]),
            f"\\textbf{{{p_fdr}}}" if r["ancova_p_fdr"] < 0.05 else p_fdr,
            fmt_p(r["perm_p"]),
            num(1 / r["bf10_r0.7071"]),
            fmt_p(r["tost_p"]),
        ]) + r" \\")
        previous = family
    return "\n".join(lines) + "\n\\bottomrule\n"


def main() -> None:
    analysis = Path(sys.argv[1] if len(sys.argv) > 1 else "..").resolve()
    OUT_DIR.mkdir(exist_ok=True)
    tables = {
        "motion": motion_table,
        "confirmatory": confirmatory_table,
        "alternative": alternative_table,
        "h3targets": h3targets_table,
        "wholebrain": wholebrain_table,
        "sensitivity": sensitivity_table,
        "atlases": atlases_table,
        "influential": influential_table,
        "e1e2": e1e2_table,
        "e3": lambda a: correlation_table(a, "e3_bb_users", "e3"),
        "e4": lambda a: correlation_table(a, "e4_bb_full", "e4"),
        "e3e4plan": lambda a: extended_table(a, "plan"),
        "e3e4pers": lambda a: extended_table(a, "pers"),
        "e5": e5_table,
        "e6": e6_table,
    }
    main_tables = {"sample": sample_table, "confirmatory": confirmatory_main_table}
    MAIN_DIR.mkdir(exist_ok=True)
    for folder, group in ((OUT_DIR, tables), (MAIN_DIR, main_tables)):
        for name, build in group.items():
            (folder / f"{name}.tex").write_text(
                f"% Generated by supplement/make_tables.py from {analysis.name}/outputs*; do not edit.\n"
                + build(analysis)
            )
            print(f"{folder.relative_to(Path(__file__).parents[1])}/{name}.tex")


if __name__ == "__main__":
    main()
