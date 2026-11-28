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
WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 12: "twelve"}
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
QUOTED = {
    "h1a": ("D", "BF"), "h1b": ("D", "BF"), "h2a": ("D", "BF"), "h2b": ("D", "BF"), "DLPFC": ("D", "BF"),
    "h4a": ("D", "BF"), "h4b": ("D", "BF"), "h4c": ("D",),
}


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
    matching = ("higher_education", "large_city", "audit_c", "cudit_r",
                "stimulants_lifetime", "empathogens_lifetime", "dissociatives_lifetime")
    define("SampleMatchingMinP", fmt(min(f[v]["p"] for v in matching), 2))
    claim(all(f[v]["p"] >= SIG for v in matching),
          "nor in the variables on which the original study had matched them")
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
    # Per-test values the text quotes (the rest are in Table II): D, Cohen's d; BF, BF01
    for outcome, fields in QUOTED.items():
        r, stem = stats[outcome], TEST_STEM[outcome]
        if "D" in fields:
            define(f"{stem}D", fmt(r["cohens_d"]))
        if "BF" in fields:
            define(f"{stem}BF", fmt(bf01(r)))
    claim(len(stats) == 12, "all twelve tests")
    passed = [o for o, r in stats.items() if r["ancova_p_fdr"] < SIG]
    claim(passed == list(H3_SIGNIFICANT), "Three of the five seeds, the amygdala, mPFC and PCC ... passed correction")
    claim(all(stats[o]["cohens_d"] > 0 for o in passed), "were more strongly coupled with their targets in users")

    # H1 and H2 (DMN)
    claim(all(stats[o]["cohens_d"] > 0 and 1 / 3 < bf01(stats[o]) < 3 and stats[o]["tost_p"] >= SIG for o in ("h1a", "h1b")),
          "H1: higher in users; the Bayes factors favoured neither a difference nor its absence, and neither effect was small enough to count as equivalent to zero")
    r = stats["h2a"]
    claim(r["cohens_d"] > 0 and 1 / 3 < bf01(r) < 3 and r["tost_p"] >= SIG,
          "H2: DMN--CON higher in users, with a Bayes factor that favoured neither hypothesis and no equivalence")
    claim(bf01(stats["h2b"]) > 3 and stats["h2b"]["tost_p"] >= SIG,
          "DMN--SN: moderate evidence for no difference, but not precise enough to show equivalence")
    collapse = CONF / "h2_dmn_between" / "group_desc-h2collapse_stats.tsv"
    claim(all(stats_file_row(analysis / collapse, o)["ancova_p_fdr"] >= SIG for o in ("h2acollapse", "h2bcollapse")),
          "The same held when parcels were assigned to the networks through their 17-network labels")
    # H4
    claim(stats["h4a"]["cohens_d"] < 0 and stats["h4b"]["cohens_d"] < 0,
          "Users showed no such increase. Caudate--SMN_B connectivity was lower in users")
    claim(all(bf01(stats[o]) > 3 for o in ("h4a", "h4b")),
          "For both, the Bayes factor of the one-tailed test gave moderate evidence against the predicted increase")
    two = CONF / "h4_subcortical" / "group_desc-h4twotailed_stats.tsv"
    claim(all(stats_file_row(analysis / two, o)["ancova_p_fdr"] >= SIG for o in ("h4a", "h4b")),
          "two-tailed tests of the caudate and putamen did not pass correction either")
    claim(stats["h4b"]["tost_p"] < SIG and stats["h4a"]["tost_p"] >= SIG, "putamen--SMN_B connectivity was equivalent")
    define("HfourBTost", fmt(stats["h4b"]["tost_p"], 3))
    claim(bf01(stats["h4c"]) > 3 and stats["h4c"]["tost_p"] < SIG, "Thalamus--SMN_B: moderate evidence for the null and equivalence")
    define("HfourCTost", fmt(stats["h4c"]["tost_p"], 3))
    claim(not any(stats[o]["ancova_p_fdr"] < SIG for o in ("h1a", "h1b", "h2a", "h2b", "h4a", "h4b", "h4c")),
          "H1, H2: neither test passed correction ... none of the network hypotheses (H1, H2 and H4) separated the groups")

    # H3
    claim(all(stats[o]["perm_p"] < SIG for o in H3_SIGNIFICANT), "Permutation tests gave the same result")
    define("HthreePfdrMax", fmt(max(stats[o]["ancova_p_fdr"] for o in H3_SIGNIFICANT), 3))
    mpfc = stats["mPFC"]
    claim(3 < 1 / bf01(mpfc) < 10, "The evidence was moderate for the mPFC")
    define("HthreeMpfcBFten", fmt(1 / bf01(mpfc), 1))
    bf10s = [mpfc[f"bf10_r{s}"] for s in BF_SCALES]
    define("HthreeMpfcBFtenMin", fmt(min(bf10s), 1))
    define("HthreeMpfcBFtenMax", fmt(max(bf10s), 1))
    claim(fmt(bf01(stats["amygdala"])) == fmt(bf01(stats["PCC"])) and 1 / 3 < bf01(stats["amygdala"]) < 3,
          "For the amygdala and the PCC, it was inconclusive despite the significant tests (BF10 = 2.4 in both cases)")
    define("HthreeAmyPccBFten", fmt(1 / bf01(stats["amygdala"]), 1))
    claim(bf01(stats["dACC"]) > 3 and stats["dACC"]["tost_p"] < SIG, "The dACC seed showed no difference and was equivalent")
    define("HthreeDaccTost", fmt(stats["dACC"]["tost_p"], 3))
    claim(1 / 3 < bf01(stats["DLPFC"]) < 3, "The DLPFC seed did not pass correction, and its Bayes factor favoured neither hypothesis")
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
    define("HthreeTargetPairs", str(len(pairs)))
    define("HthreeTargetPositive", str(sum(d > 0 for d in pairs.values())))
    define("HthreeTargetAmyPhg", fmt(pairs[("amygdala", "parahippocampal")]))
    define("HthreeTargetMpfcFus", fmt(pairs[("mPFC", "fusiform")]))
    define("HthreeTargetPccPhg", fmt(pairs[("PCC", "parahippocampal")]))
    define("HthreeTargetAmyFp", fmt(pairs[("amygdala", "frontalpole")]))

    cohort = primary_cohort(analysis)
    values = [r for r in read_tsv(analysis / CONF / "h3_seed_emotional" / "group_desc-h3_values.tsv") if r["sub"] in cohort]
    define("HthreeMpfcPccR", fmt(correlation([float(r["mPFC"]) for r in values], [float(r["PCC"]) for r in values])))

    overlap = CONF / "h3_seed_emotional" / "group_desc-h3overlap_stats.tsv"
    p_overlap = {s: stats_file_row(analysis / overlap, f"{s}overlap")["ancova_p_fdr"] for s in H3_SEEDS}
    claim([s for s, p in p_overlap.items() if p < SIG] == list(H3_SIGNIFICANT),
          "so did the registered variant in which voxels shared by a seed and a target count for both")

    whole = {r["seed"]: r for r in read_tsv(analysis / CONF / "h3_seed_emotional" / "wholebrain" / "group_desc-wholebrain_summary.tsv")}
    claim(all(int(r["n_voxels_p_fwe_below_05"]) == 0 for r in whole.values()), "no voxel surviving family-wise error correction for any seed")


def sensitivity(analysis: Path) -> None:
    """Results, sensitivity and robustness; Discussion repeats the counts."""
    variants = [(name, folder, sub) for name, folder, sub in VARIANTS if name != "primary"]
    claim(len(variants) == 9, "stable in direction across nine variants of the analysis")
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
    claim(sorted(all_three) == ["meditation", "n67", "nonsteady", "schaefer400", "tpl2009c"],
          "All three passed in five variants: meditation hours, N = 67 at FD 0.5 mm, Schaefer 400, "
          "the atlases in the template space of the data and the non-steady-state regressors")
    claim(passing["nosdc"] == ["mPFC"] and sum(len(p) == 0 for p in passing.values()) == 3,
          "passing the correction in three of them and, for the mPFC, in a fourth")
    claim(passing["power264"] == [], "lost in three of these variants, including the Power 264 atlas")

    define("SensPassPfdrMax", fmt(max(res[n][s]["ancova_p_fdr"] for n in all_three for s in H3_SIGNIFICANT), 3))
    claim(res["schaefer400"]["mPFC"]["cohens_d"] == max(ds), "With Schaefer 400, the mPFC effect was the largest of all variants")
    define("SensSchaeferMpfcD", fmt(res["schaefer400"]["mPFC"]["cohens_d"]))
    define("SensSchaeferMpfcBFten", fmt(res["schaefer400"]["mPFC"]["bf10_r0.7071"], 0))
    review = [r["ancova_p_fdr"] for n in ("n62fd05", "n62fd03") for r in res[n].values()]
    claim(all(SIG <= p < 0.06 for p in review), "all three fell just short of significance")
    define("SensReviewPfdrMin", fmt(min(review), 3))
    define("SensReviewPfdrMax", fmt(max(review), 3))
    power = res["power264"]
    define("SensPowerDmin", fmt(min(r["cohens_d"] for r in power.values())))
    define("SensPowerDmax", fmt(max(r["cohens_d"] for r in power.values())))
    claim(len({fmt(r["ancova_p_fdr"], 3) for r in power.values()}) == 1, "Power 264: p_FDR = 0.112")
    define("SensPowerPfdr", fmt(power["mPFC"]["ancova_p_fdr"], 3))
    # decision 019: the registered atlases in the template space of the data
    tpl = {o: stats_file_row(variant_path(analysis, "outputs_tpl2009c", None, path), o) for _, path, o in CONFIRMATORY}
    prim = {o: stats_file_row(analysis / CONF / path, o) for _, path, o in CONFIRMATORY}
    unstable = [o for o in tpl if prim[o]["tost_p"] < SIG <= tpl[o]["tost_p"]]
    claim(unstable == ["dACC", "h4c"], "the dACC and thalamus outcomes were no longer equivalent between groups")
    claim(all(bf01(tpl[o]) > 3 for o in unstable), "their Bayes factors still favoured no difference")
    claim(all(prim[o]["tost_p"] >= SIG or tpl[o]["tost_p"] < SIG for o in tpl if o not in unstable),
          "Two equivalence tests were less stable (no other equivalence result changed)")
    define("SensTplDaccTost", fmt(tpl["dACC"]["tost_p"], 3))
    define("SensTplThalamusTost", fmt(tpl["h4c"]["tost_p"], 3))
    define("SensTplDaccBF", fmt(bf01(tpl["dACC"])))
    define("SensTplThalamusBF", fmt(bf01(tpl["h4c"])))
    nosdc = res["nosdc"]
    define("SensNosdcDmin", fmt(min(r["cohens_d"] for r in nosdc.values())))
    define("SensNosdcDmax", fmt(max(r["cohens_d"] for r in nosdc.values())))
    define("SensNosdcMpfcPfdr", fmt(nosdc["mPFC"]["ancova_p_fdr"], 3))
    # decision 020: one regressor per initial non-steady-state volume
    ns = {o: stats_file_row(variant_path(analysis, "outputs_nonsteady", None, path), o) for _, path, o in CONFIRMATORY}
    define("SensNonsteadyMaxDdiff", fmt(max(abs(ns[o]["cohens_d"] - prim[o]["cohens_d"]) for o in ns)))
    claim(all((ns[o]["ancova_p_fdr"] < SIG) == (prim[o]["ancova_p_fdr"] < SIG)
              and (ns[o]["tost_p"] < SIG) == (prim[o]["tost_p"] < SIG) for o in ns),
          "With the non-steady-state regressors, every test reached the same conclusion")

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
    for name, folder in (("NreviewCohort", "outputs_fd05"), ("Nnosdc", "outputs_nosdc")):
        h1a = read_tsv(analysis / folder / "confirmatory" / "h1_within_dmn" / "group_desc-h1a_stats.tsv")[0]
        define(f"{name}Users", h1a["n_users"])
        define(f"{name}Nonusers", h1a["n_nonusers"])
        claim(int(h1a["n_users"]) + int(h1a["n_nonusers"]) == int(macros[name]), f"{name}: users + non-users = N")
    review_flagged = {r["sub"] for r in read_tsv(analysis / "outputs_fd05" / "qc" / "motion_summary.tsv") if r["excluded_cohort"] == "True"}
    rule_03 = {r["sub"] for r in read_tsv(analysis / "outputs" / "qc" / "motion_summary.tsv") if r["excluded"] == "True"}
    claim(len(review_flagged) == 5 and len(review_flagged & rule_03) == 3,
          "the five participants flagged by a visual review ... three of the five are also removed by the registered rule at 0.3 mm")
    claim(len(review_flagged - rule_03) == 2, "Two variants with two further participants excluded for high mean or peak FD")
    claim(int(macros["Nprimary"]) - int(macros["Nnosdc"]) == 2, "Without the two users whose runs were not corrected")
    claim(n_of("outputs_tpl2009c") == macros["Nprimary"], "the atlas-space variant keeps the primary cohort")
    claim(n_of("outputs_nonsteady") == macros["Nprimary"], "the non-steady-state variant keeps the primary cohort")
    cohort = {r["sub"] for r in read_tsv(analysis / "outputs" / "qc" / "motion_summary.tsv") if r["excluded"] == "False"}
    nonsteady = {}
    for path in sorted((analysis / "outputs_nonsteady" / "confounds").glob("*_regressors.tsv")):
        sub = f"sub-{int(path.name.split('_')[0][4:]):02d}"  # file names carry three digits
        with path.open() as f:
            n = sum(c.startswith("non_steady_state") for c in f.readline().rstrip("\n").split("\t"))
        if n and sub in cohort:
            nonsteady[sub] = n
    claim(len(nonsteady) == 7 and sum(nonsteady.values()) == 8, "eight volumes in seven participants (decision 020)")
    define("NnonsteadyParticipants", WORDS[len(nonsteady)])  # in words, as counts below ten in the prose
    define("NnonsteadyVolumes", WORDS[sum(nonsteady.values())])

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
    define("EoneModularityBF", fmt(bf01(m)))
    rest = [bf01(e1[o]) for o in ("global_efficiency", "mean_strength", "participation")]
    claim(min(rest) > 3, "global efficiency, mean strength and participation gave moderate evidence for no difference")
    define("EoneBFmin", fmt(min(rest), 1))
    define("EoneBFmax", fmt(max(rest), 1))
    dna = e2["e2dna"]
    claim(1 / 3 < bf01(dna) < 3, "The participation coefficient of the DMN (E2) was inconclusive")
    define("EtwoD", fmt(dna["cohens_d"]))
    define("EtwoBF", fmt(bf01(dna)))
    claim(bf01(e5["e5"]) > 3, "The transmodal--unimodal signature of the acute state (E5) was absent")
    define("EfiveD", fmt(e5["e5"]["cohens_d"]))
    define("EfiveBF", fmt(bf01(e5["e5"])))
    dan = e5["e5broaddan"]
    claim(dan["tost_p"] < SIG, "a broad transmodal x unimodal set including the DAN was equivalent between groups")
    define("EfiveDanTost", fmt(dan["tost_p"], 3))
    claim(all(bf01(r) > 3 for r in e6.values()), "All four Bayes factors gave moderate evidence for no difference")
    define("EsixVentralD", fmt(e6["e6vtha"]["cohens_d"]))
    define("EsixDorsalD", fmt(e6["e6dtha"]["cohens_d"]))
    define("EsixTianVentralD", fmt(e6["e6vthatian"]["cohens_d"]))
    define("EsixTianDorsalD", fmt(e6["e6dthatian"]["cohens_d"]))

    e3 = read_tsv(analysis / EXPL / "e3_bb_users" / "group_desc-e3_stats.tsv")
    claim(len({r["fc"] for r in e3}) == 6 and len({r["behaviour"] for r in e3}) == 4,
          "the six registered connectivity indices and lifetime psychedelic experiences, the two PIQ scales or meditation hours")
    define("EthreeCount", str(len(e3)))
    claim(min(float(r["p_fdr"]) for r in e3) >= SIG and min(float(r["partial_p_fdr"]) for r in e3) >= SIG,
          "none of the Spearman correlations survived FDR correction")
    define("EthreeMinPfdr", fmt(min(float(r["p_fdr"]) for r in e3), 3))
    top = max(e3, key=lambda r: abs(float(r["rho"])))
    claim((top["fc"], top["behaviour"]) == ("h4c", "piq_gap") and float(top["rho"]) < 0,
          "the largest was a negative correlation between thalamus--SMN_B connectivity and the goals-and-adaptive-patterns scale")
    define("EthreeTopRho", fmt(float(top["rho"])))
    define("EthreeTopP", fmt(float(top["p"]), 3))
    e4 = read_tsv(analysis / EXPL / "e4_bb_full" / "group_desc-e4_stats.tsv")
    claim({r["behaviour"] for r in e4} == {"lifetime_psychedelics", "meditation_hours"},
          "In the full sample (E4), the correlations with lifetime psychedelic experiences and meditation hours")
    define("EfourMaxAbsRho", ceil_to(max(abs(float(r["rho"])) for r in e4), 2))
    claim(all(float(r["p_fdr"]) >= SIG and float(r["partial_p_fdr"]) >= SIG for r in e4),
          "Across both groups (E4) ... none passed correction")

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


def atlas_space(analysis: Path) -> None:
    """Methods, functional connectivity: overlap of the regions between the atlas spaces (decision 019)."""
    rows = read_tsv(analysis / "outputs" / "qc" / "atlas_space_overlap.tsv")
    claim(all(r["below_reference"] == "False" for r in rows),
          "The regions overlapped closely between the two spaces (every region above its one-voxel reference, decision 019)")
    shares = [float(r["containment"]) for r in rows]
    define("AtlasContainMin", fmt(100 * min(shares), 0))
    define("AtlasContainMax", fmt(100 * max(shares), 0))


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
    for part in (sample, motion, confirmatory, sensitivity, exploratory, atlas_space, power):
        part(analysis)
    lines = [f"% Generated by make_numbers.py from {analysis.name}/outputs*; do not edit."]
    lines += [f"\\newcommand{{\\{name}}}{{{text}}}" for name, text in macros.items()]
    OUT.write_text("\n".join(lines) + "\n")
    print(f"numbers.tex ({len(macros)} values)")


if __name__ == "__main__":
    main()
