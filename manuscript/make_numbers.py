"""Write numbers.tex: every result the main text quotes, as a LaTeX macro.

Usage: python3 make_numbers.py ..  (`make numbers`)

Results, Discussion and Methods write ``$d = \\HthreeMpfcD$`` where they
report a value from the analysis, and this script defines each macro from the
analysis repository's outputs*/ and config/ folders, rounded as the text
reports it. Sentences that state a result in words (how many tests passed, in
which direction, which pair was largest) are checked with ``claim``: the
script stops and quotes the sentence when the outputs no longer support it.
Standard library only, like supplement/make_tables.py.
"""

import math
import sys
from pathlib import Path
from statistics import correlation

from supplement.make_tables import (
    BF_SCALES,
    CONF,
    CONFIRMATORY,
    EXPL,
    H3_SEEDS,
    VARIANTS,
    h3_target_d,
    influential_rows,
    primary_cohort,
    read_tsv,
    stats_file_row,
    stats_row,
    variant_path,
)

OUT = Path(__file__).parent / "numbers.tex"
WORDS = {2: "two", 3: "three", 5: "five", 6: "six", 7: "seven", 10: "ten", 12: "twelve"}
SIG = 0.05

macros: dict[str, str] = {}


def fmt(x: float, digits: int = 2) -> str:
    """Fixed decimals; a negative value gets a math minus in text and math mode."""
    text = f"{x:.{digits}f}"
    if float(text) == 0:
        text = text.lstrip("-")
    return f"\\ensuremath{{{text}}}" if text.startswith("-") else text


def trim(x: float, digits: int = 1) -> str:
    """Like fmt, without decimals for a whole number (a median of 19, not 19.0)."""
    return str(int(x)) if float(x).is_integer() else fmt(x, digits)


def ceil_to(x: float, digits: int) -> str:
    """Upper bound at ``digits`` decimals (for "all at most ...")."""
    return fmt(math.ceil(x * 10**digits - 1e-9) / 10**digits, digits)


def floor_to(x: float, digits: int) -> str:
    """Lower bound at ``digits`` decimals (for "all at least ...")."""
    return fmt(math.floor(x * 10**digits + 1e-9) / 10**digits, digits)


def define(name: str, text: str) -> None:
    if not name.isalpha():
        raise ValueError(f"macro names are letters only: {name}")
    if name in macros:
        raise ValueError(f"defined twice: {name}")
    macros[name] = text


def claim(holds: bool, sentence: str) -> None:
    """Stop when a sentence of the text is no longer true of the outputs."""
    if not holds:
        raise SystemExit(f"make_numbers.py: the outputs no longer support the text: {sentence!r}")


# Short macro stems of the confirmatory tests (letters only, so no H1a)
TEST_STEM = {
    "h1a": "HoneA", "h1b": "HoneB", "h2a": "HtwoA", "h2b": "HtwoB",
    "amygdala": "HthreeAmy", "dACC": "HthreeDacc", "DLPFC": "HthreeDlpfc",
    "mPFC": "HthreeMpfc", "PCC": "HthreePcc",
    "h4a": "HfourA", "h4b": "HfourB", "h4c": "HfourC",
}
H3_SIGNIFICANT = ("amygdala", "mPFC", "PCC")


def bf01(r: dict, scale: str = "0.7071") -> float:
    return 1 / r[f"bf10_r{scale}"]


def sample(analysis: Path) -> None:
    """Results, sample paragraph; Ns used throughout."""
    people = read_tsv(analysis / "config" / "participants.tsv")
    define("NscannedTotal", str(len(people)))
    define("NscannedUsers", str(sum(p["group"] == "users" for p in people)))
    define("NscannedNonusers", str(sum(p["group"] == "nonusers" for p in people)))
    rows = {r["variable"]: r for r in read_tsv(analysis / "outputs" / "reporting" / "sample_characteristics.tsv")}
    f = {k: {c: float(v) if v not in ("", None) else None for c, v in r.items() if c not in ("variable", "summary", "test")}
         for k, r in rows.items()}
    n_users, n_nonusers = int(f["n"]["users_a"]), int(f["n"]["nonusers_a"])
    define("Nprimary", str(n_users + n_nonusers))
    define("NprimaryUsers", str(n_users))
    define("NprimaryNonusers", str(n_nonusers))

    path = {r["fd_threshold"]: r for r in read_tsv(analysis / "outputs" / "reporting" / "motion_rule_path.tsv")}
    at03 = path["0.3"]
    claim((at03["n_excluded"], at03["n_excluded_nonusers"], at03["n_excluded_users"]) == ("3", "2", "1"),
          "three participants crossed this rule (two non-users, one user)")
    claim(int(at03["n_retained"]) == n_users + n_nonusers, "leaving 32 users and 32 non-users")
    claim(int(path["0.2"]["n_excluded"]) == 10, "where ten participants exceeded the 30% rule")
    define("NfdPointTwo", path["0.2"]["n_retained"])
    define("NfdPointOneFive", path["0.15"]["n_retained"])

    define("SampleAgeUsers", fmt(f["age"]["users_a"], 1))
    define("SampleAgeNonusers", fmt(f["age"]["nonusers_a"], 1))
    sex = f["sex"]
    claim(sex["users_a"] == sex["nonusers_a"] and sex["users_b"] == sex["nonusers_b"],
          "18 women and 14 men in each group")
    define("SampleWomen", str(int(sex["users_a"])))
    define("SampleMen", str(int(sex["users_b"])))
    define("SampleFdUsers", fmt(f["mean_fd"]["users_a"], 3))
    define("SampleFdNonusers", fmt(f["mean_fd"]["nonusers_a"], 3))
    define("SampleFdP", fmt(f["mean_fd"]["p"], 2))
    define("SampleFlaggedUsers", fmt(f["flagged_pct"]["users_a"], 1))
    define("SampleFlaggedNonusers", fmt(f["flagged_pct"]["nonusers_a"], 1))
    define("SampleFlaggedP", fmt(f["flagged_pct"]["p"], 2))
    define("SampleLifetimeMedian", trim(f["lifetime_psychedelics"]["users_a"]))
    define("SampleLifetimeIqr", fmt(f["lifetime_psychedelics"]["users_b"], 1))
    define("SampleLastyearMedian", trim(f["lastyear_psychedelics"]["users_a"]))
    define("SampleMeditationUsers", trim(f["meditation_hours"]["users_a"]))
    define("SampleMeditationNonusers", trim(f["meditation_hours"]["nonusers_a"]))
    define("SampleMeditationP", fmt(f["meditation_hours"]["p"], 2))
    claim(all(f[v]["p"] >= SIG for v in ("age", "sex", "mean_fd", "flagged_pct", "meditation_hours")),
          "Users and non-users did not differ in age, sex, mean FD or the share of flagged volumes")


def motion(analysis: Path) -> None:
    """Results, motion paragraph; Methods and Discussion repeat the FD 0.3 values."""
    first = read_tsv(analysis / "outputs_n67" / "qc" / "qcfc_summary.tsv")[0]
    primary = read_tsv(analysis / "outputs" / "qc" / "qcfc_summary.tsv")[0]
    fd02 = read_tsv(analysis / "outputs_fd02" / "qc" / "qcfc_summary.tsv")[0]
    claim(float(first["mean_fc_fd_p"]) < SIG and float(primary["mean_fc_fd_p"]) < SIG,
          "the correlation weakened but remained")
    define("QcfcFirstRho", fmt(float(first["mean_fc_fd_rho"])))
    define("QcfcFirstP", fmt(float(first["mean_fc_fd_p"]), 3))
    define("QcfcRho", fmt(float(primary["mean_fc_fd_rho"])))
    define("QcfcP", fmt(float(primary["mean_fc_fd_p"]), 3))
    define("QcfcEdgesFirst", fmt(100 * float(first["frac_significant"]), 1))
    define("QcfcEdges", fmt(100 * float(primary["frac_significant"]), 1))
    define("QcfcDistanceR", fmt(float(primary["distance_r"]), 3))
    define("QcfcFdPointTwoRho", fmt(float(fd02["mean_fc_fd_rho"])))


def confirmatory(analysis: Path) -> None:
    """Results, confirmatory tests and H3; Discussion repeats several."""
    stats = {outcome: stats_row(analysis, path, outcome) for _, path, outcome in CONFIRMATORY}
    for outcome, r in stats.items():
        stem = TEST_STEM[outcome]
        define(f"{stem}D", fmt(r["cohens_d"]))
        define(f"{stem}Dlo", fmt(r["d_ci_low"]))
        define(f"{stem}Dhi", fmt(r["d_ci_high"]))
        if outcome not in ("dACC", "h4a", "h4b"):  # dACC's is not quoted; H4a and H4b share one
            define(f"{stem}Pfdr", fmt(r["ancova_p_fdr"], 3))
        if outcome not in ("amygdala", "PCC"):  # one value quoted for both
            define(f"{stem}BF", fmt(bf01(r)))
    claim(len(stats) == 12, "all twelve tests")
    passed = [o for o, r in stats.items() if r["ancova_p_fdr"] < SIG]
    claim(passed == list(H3_SIGNIFICANT), "Three passed FDR correction, all in H3")
    claim(all(stats[o]["cohens_d"] > 0 for o in passed), "all with higher connectivity in users")
    moderate = [o for o, r in stats.items() if bf01(r) > 3]
    claim(len(moderate) == 5, "five gave moderate evidence against the tested effect")
    claim(sum(stats[o]["tost_p"] < SIG for o in moderate) == 3, "three of them also equivalent to zero")
    define("ConfirmatoryMaxD", fmt(max(abs(r["cohens_d"]) for r in stats.values())))

    # H1
    for o in ("h1a", "h1b"):
        claim(1 / 3 < bf01(stats[o]) < 3 and stats[o]["tost_p"] >= SIG and stats[o]["cohens_d"] > 0,
              "The within-DMN results (H1) were inconclusive ... higher in users ... neither equivalent")
    define("HoneATost", fmt(stats["h1a"]["tost_p"], 2))
    define("HoneBTost", fmt(stats["h1b"]["tost_p"], 2))
    # H2
    claim(1 / 3 < bf01(stats["h2a"]) < 3 and stats["h2a"]["cohens_d"] > 0, "DMN--CON higher in users, inconclusive")
    claim(bf01(stats["h2b"]) > 3 and stats["h2b"]["tost_p"] >= SIG, "DMN--SN moderate evidence for no difference but no equivalence")
    define("HtwoBTost", fmt(stats["h2b"]["tost_p"], 3))
    collapse = CONF / "h2_dmn_between" / "group_desc-h2collapse_stats.tsv"
    define("HtwoACollapsePfdr", fmt(stats_file_row(analysis / collapse, "h2acollapse")["ancova_p_fdr"], 3))
    define("HtwoBCollapsePfdr", fmt(stats_file_row(analysis / collapse, "h2bcollapse")["ancova_p_fdr"], 3))
    # H4
    claim(stats["h4a"]["cohens_d"] < 0 and stats["h4b"]["cohens_d"] < 0, "The one-tailed tests for the caudate and putamen went the other way")
    claim(fmt(stats["h4a"]["ancova_p_fdr"], 3) == fmt(stats["h4b"]["ancova_p_fdr"], 3), "both p_FDR = 0.977")
    define("HfourABPfdr", fmt(stats["h4a"]["ancova_p_fdr"], 3))
    two = CONF / "h4_subcortical" / "group_desc-h4twotailed_stats.tsv"
    define("HfourATwoTailedPfdr", fmt(stats_file_row(analysis / two, "h4a")["ancova_p_fdr"], 3))
    define("HfourBTwoTailedPfdr", fmt(stats_file_row(analysis / two, "h4b")["ancova_p_fdr"], 3))
    claim(stats["h4b"]["tost_p"] < SIG and stats["h4a"]["tost_p"] >= SIG, "putamen--SMN_B connectivity was equivalent")
    define("HfourBTost", fmt(stats["h4b"]["tost_p"], 3))
    claim(bf01(stats["h4c"]) > 3 and stats["h4c"]["tost_p"] < SIG, "Thalamus--SMN_B: moderate evidence for the null and equivalence")
    define("HfourCTost", fmt(stats["h4c"]["tost_p"], 3))
    claim(not any(stats[o]["ancova_p_fdr"] < SIG for o in ("h1a", "h1b", "h2a", "h2b", "h4a", "h4b", "h4c")),
          "none of the tests of within-DMN, DMN between-network or subcortical--sensorimotor connectivity separated the groups")

    # H3
    for o in H3_SIGNIFICANT:
        define(f"{TEST_STEM[o]}Perm", fmt(stats[o]["perm_p"], 3))
    mpfc = stats["mPFC"]
    claim(3 < 1 / bf01(mpfc) < 10, "The evidence was moderate for the mPFC")
    define("HthreeMpfcBFten", fmt(1 / bf01(mpfc), 1))
    bf10s = [mpfc[f"bf10_r{s}"] for s in BF_SCALES]
    define("HthreeMpfcBFtenMin", fmt(min(bf10s), 1))
    define("HthreeMpfcBFtenMax", fmt(max(bf10s), 1))
    claim(fmt(bf01(stats["amygdala"])) == fmt(bf01(stats["PCC"])) and 1 / 3 < bf01(stats["amygdala"]) < 3,
          "inconclusive for the amygdala and the PCC (BF01 = 0.42, BF10 = 2.4)")
    define("HthreeAmyPccBF", fmt(bf01(stats["amygdala"])))
    define("HthreeAmyPccBFten", fmt(1 / bf01(stats["amygdala"]), 1))
    claim(bf01(stats["dACC"]) > 3 and stats["dACC"]["tost_p"] < SIG, "The dACC seed showed no difference and was equivalent")
    define("HthreeDaccTost", fmt(stats["dACC"]["tost_p"], 3))
    claim(1 / 3 < bf01(stats["DLPFC"]) < 3, "the DLPFC seed gave an inconclusive result")
    ds = [stats[o]["cohens_d"] for o in H3_SIGNIFICANT]
    define("HthreeDmin", fmt(min(ds)))
    define("HthreeDmax", fmt(max(ds)))

    # H3 targets, descriptive
    targets = h3_target_d(analysis)
    pairs = {(s, t): d for s in H3_SIGNIFICANT for t, d in targets[s].items() if d is not None}
    claim([k for k, d in pairs.items() if d <= 0] == [("amygdala", "parahippocampal")],
          "positive for every target of the amygdala, mPFC and PCC seeds except amygdala--parahippocampal gyrus")
    top = sorted(pairs, key=pairs.get, reverse=True)[:3]
    claim(top == [("mPFC", "fusiform"), ("PCC", "parahippocampal"), ("amygdala", "frontalpole")],
          "largest for mPFC--fusiform gyrus, PCC--parahippocampal gyrus and amygdala--frontal pole")
    every = {(s, t): d for s, row in targets.items() for t, d in row.items() if d is not None}
    claim(max(every, key=every.get) == ("DLPFC", "amygdala"), "the largest single pair, DLPFC--amygdala")
    dacc = [d for d in targets["dACC"].values() if d is not None]
    claim(min(dacc) < 0 < max(dacc), "the dACC seed had differences of both signs")
    define("HthreeTargetAmyPhg", fmt(pairs[("amygdala", "parahippocampal")]))
    define("HthreeTargetMpfcFus", fmt(pairs[("mPFC", "fusiform")]))
    define("HthreeTargetPccPhg", fmt(pairs[("PCC", "parahippocampal")]))
    define("HthreeTargetAmyFp", fmt(pairs[("amygdala", "frontalpole")]))
    define("HthreeTargetDlpfcAmy", fmt(every[("DLPFC", "amygdala")]))

    cohort = primary_cohort(analysis)
    values = [r for r in read_tsv(analysis / CONF / "h3_seed_emotional" / "group_desc-h3_values.tsv") if r["sub"] in cohort]
    define("HthreeMpfcPccR", fmt(correlation([float(r["mPFC"]) for r in values], [float(r["PCC"]) for r in values])))

    overlap = CONF / "h3_seed_emotional" / "group_desc-h3overlap_stats.tsv"
    p_overlap = {s: stats_file_row(analysis / overlap, f"{s}overlap")["ancova_p_fdr"] for s in H3_SEEDS}
    claim([s for s, p in p_overlap.items() if p < SIG] == list(H3_SIGNIFICANT)
          and len({fmt(p_overlap[s], 3) for s in H3_SIGNIFICANT}) == 1,
          "the same three seeds passed FDR correction (p_FDR = 0.045 each)")
    define("HthreeOverlapPfdr", fmt(p_overlap["mPFC"], 3))

    whole = {r["seed"]: r for r in read_tsv(analysis / CONF / "h3_seed_emotional" / "wholebrain" / "group_desc-wholebrain_summary.tsv")}
    claim(all(int(r["n_voxels_p_fwe_below_05"]) == 0 for r in whole.values()), "no voxel surviving family-wise error correction for any seed")
    best = min(whole, key=lambda s: float(whole[s]["min_p_fwe_tfce"]))
    claim(best == "mPFC", "smallest corrected p, for the mPFC seed")
    define("WholebrainMinP", f"{float(whole[best]['min_p_fwe_tfce']):.2f}")


def sensitivity(analysis: Path) -> None:
    """Results, sensitivity and robustness; Discussion repeats the counts."""
    variants = [(name, folder, sub) for name, folder, sub in VARIANTS if name != "primary"]
    claim(len(variants) == 7, "all seven variants")
    h3 = {seed: path for label, path, seed in CONFIRMATORY if seed in H3_SEEDS}
    res = {
        name: {seed: stats_file_row(variant_path(analysis, folder, sub, h3[seed]), seed) for seed in H3_SIGNIFICANT}
        for name, folder, sub in variants
    }
    ds = [r["cohens_d"] for v in res.values() for r in v.values()]
    claim(min(ds) > 0, "the amygdala, mPFC and PCC effects kept their direction in every variant")
    define("SensDmin", fmt(min(ds)))
    define("SensDmax", fmt(max(ds)))
    passing = {name: [s for s, r in v.items() if r["ancova_p_fdr"] < SIG] for name, v in res.items()}
    all_three = [n for n, p in passing.items() if len(p) == 3]
    claim(sorted(all_three) == ["meditation", "n67", "schaefer400"],
          "Adding meditation hours left them significant, as did N = 67 and the Schaefer 400 parcellation")
    claim(passing["nosdc"] == ["mPFC"] and sum(len(p) == 0 for p in passing.values()) == 3,
          "passing the correction in three of them and, for the mPFC, in a fourth")
    claim(passing["power264"] == [], "lost in three of these variants, including the Power 264 atlas")

    for name, stem in (("meditation", "SensMeditation"), ("n67", "SensNsixtyseven"), ("schaefer400", "SensSchaefer")):
        for seed in H3_SIGNIFICANT:
            define(f"{stem}{TEST_STEM[seed][6:]}Pfdr", fmt(res[name][seed]["ancova_p_fdr"], 3))
    define("SensSchaeferMpfcD", fmt(res["schaefer400"]["mPFC"]["cohens_d"]))
    define("SensSchaeferMpfcBFten", fmt(res["schaefer400"]["mPFC"]["bf10_r0.7071"], 0))
    review = [r["ancova_p_fdr"] for n in ("n62fd05", "n62fd03") for r in res[n].values()]
    define("SensReviewPfdrMin", fmt(min(review), 3))
    define("SensReviewPfdrMax", fmt(max(review), 3))
    power = res["power264"]
    define("SensPowerDmin", fmt(min(r["cohens_d"] for r in power.values())))
    define("SensPowerDmax", fmt(max(r["cohens_d"] for r in power.values())))
    claim(len({fmt(r["ancova_p_fdr"], 3) for r in power.values()}) == 1, "Power 264: p_FDR = 0.112")
    define("SensPowerPfdr", fmt(power["mPFC"]["ancova_p_fdr"], 3))
    nosdc = res["nosdc"]
    define("SensNosdcDmin", fmt(min(r["cohens_d"] for r in nosdc.values())))
    define("SensNosdcDmax", fmt(max(r["cohens_d"] for r in nosdc.values())))
    define("SensNosdcMpfcPfdr", fmt(nosdc["mPFC"]["ancova_p_fdr"], 3))
    claim(fmt(nosdc["amygdala"]["ancova_p_fdr"], 3) == fmt(nosdc["PCC"]["ancova_p_fdr"], 3),
          "0.056 for the amygdala and PCC")
    define("SensNosdcAmyPfdr", fmt(nosdc["amygdala"]["ancova_p_fdr"], 3))

    for name, folder, sub in variants:
        for label, path, outcome in CONFIRMATORY:
            file = variant_path(analysis, folder, sub, path)
            if outcome in H3_SEEDS or file is None:
                continue
            claim(stats_file_row(file, outcome)["ancova_p_fdr"] >= SIG,
                  f"The conclusions for H1, H2 and H4 were the same in every variant ({name}, {label})")

    # Ns of the cohort variants
    def n_of(folder: str) -> str:
        return str(sum(r["excluded"] == "False" and r["excluded_cohort"] == "False"
                       for r in read_tsv(analysis / folder / "qc" / "motion_summary.tsv")))
    define("NreviewCohort", n_of("outputs_fd05"))
    claim(n_of("outputs_fd03") == macros["NreviewCohort"], "N = 62, at FD 0.5 and 0.3 mm")
    define("Nnosdc", n_of("outputs_nosdc"))
    review_flagged = {r["sub"] for r in read_tsv(analysis / "outputs_fd05" / "qc" / "motion_summary.tsv") if r["excluded_cohort"] == "True"}
    rule_03 = {r["sub"] for r in read_tsv(analysis / "outputs" / "qc" / "motion_summary.tsv") if r["excluded"] == "True"}
    claim(len(review_flagged) == 5 and len(review_flagged & rule_03) == 3,
          "the five participants flagged by a visual review ... three of the five are also removed by the registered rule at 0.3 mm")
    claim(len(review_flagged - rule_03) == 2, "Two variants with two further participants excluded for high mean or peak FD")
    claim(int(macros["Nprimary"]) - int(macros["Nnosdc"]) == 2, "Without the two users whose runs were not corrected")

    rows = influential_rows(analysis)
    claim(all(n == 0 for *_, n in rows), "No participant was an influential observation under the registered criterion")
    define("InfluentialMaxResidual", fmt(max(abs(z) for _, z, _, _ in rows)))


def exploratory(analysis: Path) -> None:
    """Results, exploratory analyses; Discussion repeats E5 and the brain-behaviour correlations."""
    def row(sub: str, name: str, outcome: str) -> dict:
        return stats_file_row(analysis / EXPL / sub / f"group_desc-{name}_stats.tsv", outcome)

    e1 = {o: row("e1_graph", "e1", o) for o in ("modularity", "global_efficiency", "mean_strength", "participation")}
    e2 = {o: row("e2_participation", "e2", o) for o in ("e2dna", "e2default")}
    e5 = {"e5": row("e5_transmodal", "e5", "e5"), **{o: row("e5_transmodal", "e5broad", o) for o in ("e5broad", "e5broaddan")}}
    e6 = {**{o: row("e6_thalamic_nuclei", "e6saranathan", o) for o in ("e6vtha", "e6dtha")},
          **{o: row("e6_thalamic_nuclei", "e6tian", o) for o in ("e6vthatian", "e6dthatian")}}
    claim(all(r["ancova_p_fdr"] >= SIG for g in (e1, e2, e5, e6) for r in g.values()),
          "None of the exploratory group comparisons (E1, E2, E5, E6) showed a difference")
    m = e1["modularity"]
    claim(m["cohens_d"] > 0, "modularity was slightly higher in users")
    define("EoneModularityD", fmt(m["cohens_d"]))
    define("EoneModularityPfdr", fmt(m["ancova_p_fdr"], 3))
    define("EoneModularityBF", fmt(bf01(m)))
    rest = [bf01(e1[o]) for o in ("global_efficiency", "mean_strength", "participation")]
    claim(min(rest) > 3, "global efficiency, mean strength and participation gave moderate evidence for no difference")
    define("EoneBFmin", fmt(min(rest), 1))
    define("EoneBFmax", fmt(max(rest), 1))
    dna = e2["e2dna"]
    claim(1 / 3 < bf01(dna) < 3, "The participation coefficient of the DMN (E2) was inconclusive")
    define("EtwoD", fmt(dna["cohens_d"]))
    define("EtwoPfdr", fmt(dna["ancova_p_fdr"], 3))
    define("EtwoBF", fmt(bf01(dna)))
    claim(bf01(e5["e5"]) > 3, "The transmodal--unimodal signature of the acute state (E5) was absent")
    define("EfiveD", fmt(e5["e5"]["cohens_d"]))
    define("EfiveBF", fmt(bf01(e5["e5"])))
    dan = e5["e5broaddan"]
    claim(dan["tost_p"] < SIG, "a broad transmodal x unimodal set including the DAN was equivalent between groups")
    define("EfiveDanD", fmt(dan["cohens_d"]))
    define("EfiveDanBF", fmt(bf01(dan)))
    define("EfiveDanTost", fmt(dan["tost_p"], 3))
    claim(e6["e6dtha"]["tost_p"] < SIG, "dorsal group: TOST p = 0.033")
    define("EsixVentralD", fmt(e6["e6vtha"]["cohens_d"]))
    define("EsixVentralBF", fmt(bf01(e6["e6vtha"])))
    define("EsixDorsalD", fmt(e6["e6dtha"]["cohens_d"]))
    define("EsixDorsalBF", fmt(bf01(e6["e6dtha"])))
    define("EsixDorsalTost", fmt(e6["e6dtha"]["tost_p"], 3))
    define("EsixTianVentralD", fmt(e6["e6vthatian"]["cohens_d"]))
    define("EsixTianDorsalD", fmt(e6["e6dthatian"]["cohens_d"]))

    e3 = read_tsv(analysis / EXPL / "e3_bb_users" / "group_desc-e3_stats.tsv")
    claim(len({r["fc"] for r in e3}) == 6 and len({r["behaviour"] for r in e3}) == 4,
          "the six registered connectivity indices and lifetime psychedelic experiences, the two PIQ scales or meditation hours")
    define("EthreeCount", str(len(e3)))
    claim(min(float(r["p_fdr"]) for r in e3) >= SIG and min(float(r["partial_p_fdr"]) for r in e3) >= SIG,
          "none of the Spearman correlations survived FDR correction")
    define("EthreeMinPfdr", fmt(min(float(r["p_fdr"]) for r in e3), 3))
    define("EthreeMinPartialPfdr", fmt(min(float(r["partial_p_fdr"]) for r in e3), 3))
    top = max(e3, key=lambda r: abs(float(r["rho"])))
    claim((top["fc"], top["behaviour"]) == ("h4c", "piq_gap") and float(top["rho"]) < 0,
          "the largest was a negative correlation between thalamus--SMN_B connectivity and the goals-and-adaptive-patterns scale")
    define("EthreeTopRho", fmt(float(top["rho"])))
    define("EthreeTopP", fmt(float(top["p"]), 3))
    e4 = read_tsv(analysis / EXPL / "e4_bb_full" / "group_desc-e4_stats.tsv")
    claim({r["behaviour"] for r in e4} == {"lifetime_psychedelics", "meditation_hours"},
          "In the full sample (E4), the correlations with lifetime psychedelic experiences and meditation hours")
    define("EfourMaxAbsRho", ceil_to(max(abs(float(r["rho"])) for r in e4), 2))
    define("EfourMinPfdr", floor_to(min(float(r["p_fdr"]) for r in e4), 2))
    define("EfourMinPartialPfdr", floor_to(min(float(r["partial_p_fdr"]) for r in e4), 2))

    # Discussion: H3 seeds against lifetime use (plan list, decision 016) and PERS-S
    plan = [r for r in read_tsv(analysis / EXPL / "e3_bb_users" / "group_desc-e3plan_stats.tsv")
            if r["fc"] in H3_SIGNIFICANT and r["behaviour"] == "lifetime_psychedelics"]
    claim(len(plan) == 3 and all(float(r["p_fdr"]) >= SIG for r in plan),
          "the coupling of the amygdala, mPFC and PCC seeds was not significantly correlated with the number of psychedelic experiences")
    define("PlanLifetimeRhoMin", fmt(min(float(r["rho"]) for r in plan)))
    define("PlanLifetimeRhoMax", fmt(max(float(r["rho"]) for r in plan)))
    pers = [r for sub, name in (("e3_bb_users", "e3pers"), ("e4_bb_full", "e4pers"))
            for r in read_tsv(analysis / EXPL / sub / f"group_desc-{name}_stats.tsv")]
    claim(all(float(r["p_fdr"]) >= SIG for r in pers), "It was also not related to self-reported emotional reactivity")
    top = max(pers, key=lambda r: abs(float(r["rho"])))
    define("PersTopRho", fmt(float(top["rho"])))
    define("PersTopP", fmt(float(top["p"]), 2))


def power(analysis: Path) -> None:
    """Methods, power; Discussion repeats the detectable effect of the primary cohort."""
    rows = read_tsv(analysis / "outputs" / "reporting" / "power.tsv")
    get = {(r["sample"], r["quantity"], r["d"] if r["quantity"] == "power" else ""): r for r in rows}
    claim(get[("scanned", "power", "0.5")]["n_users"] == macros["NscannedUsers"], "With N = 67 fixed by the dataset")
    define("PowerHalf", fmt(100 * float(get[("scanned", "power", "0.5")]["power"]), 0))
    define("PowerSevenTenths", fmt(100 * float(get[("scanned", "power", "0.7")]["power"]), 0))
    # The smallest d with at least 80% power, so rounded up
    define("PowerScannedMde", ceil_to(float(get[("scanned", "detectable_d", "")]["d"]), 2))
    define("PowerPrimaryMde", ceil_to(float(get[("primary", "detectable_d", "")]["d"]), 2))


def main() -> None:
    analysis = Path(sys.argv[1] if len(sys.argv) > 1 else "..").resolve()
    for part in (sample, motion, confirmatory, sensitivity, exploratory, power):
        part(analysis)
    lines = [f"% Generated by make_numbers.py from {analysis.name}/outputs*; do not edit."]
    lines += [f"\\newcommand{{\\{name}}}{{{text}}}" for name, text in macros.items()]
    OUT.write_text("\n".join(lines) + "\n")
    print(f"numbers.tex ({len(macros)} values)")


if __name__ == "__main__":
    main()
