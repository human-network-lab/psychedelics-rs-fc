import numpy as np
import pandas as pd
import pingouin as pg
import pytest
import statsmodels.formula.api as smf
from scipy import stats

from psychedelics_rs_fc.stats import (
    build_design_matrix,
    cohens_d_ci,
    compare_family,
    compare_groups,
    correlate_family,
    detectable_effect,
    fdr_correct,
    fit_ancova,
    influential_subjects,
    jzs_bayes_factors,
    permutation_pvalue,
    power_two_sample,
    studentised_residuals,
    tost_equivalence,
)

COVARIATES = ["age", "sex", "mean_fd"]
PRIORS = [0.3, 0.5, 0.7071, 1.0]


def _make_sample(group_shift=0.0, n_per_group=30, seed=0):
    """Fake cohort: outcome = group_shift * users + covariate effects + noise."""
    rng = np.random.default_rng(seed)
    n = 2 * n_per_group
    data = pd.DataFrame(
        {
            "sub": [f"sub-{i:02d}" for i in range(1, n + 1)],
            "group": ["users"] * n_per_group + ["nonusers"] * n_per_group,
            "age": rng.normal(29, 6, n),
            "sex": rng.choice(["F", "M"], n),
            "mean_fd": rng.uniform(0.05, 0.2, n),
        }
    )
    data["fc"] = (
        group_shift * (data["group"] == "users")
        + 0.01 * data["age"]
        + 0.3 * (data["sex"] == "M")
        + 2.0 * data["mean_fd"]
        + rng.normal(0, 1, n)
    )
    return data


def test_build_design_matrix_columns_and_coding():
    data = _make_sample()

    design = build_design_matrix(data, COVARIATES)

    assert list(design.columns) == ["const", "group_users", "age", "sex_M", "mean_fd"]
    assert design.loc[data["group"] == "users", "group_users"].eq(1.0).all()
    assert design.loc[data["group"] == "nonusers", "group_users"].eq(0.0).all()


def test_build_design_matrix_rejects_unexpected_group_label():
    data = _make_sample()
    data.loc[0, "group"] = "controls"

    with pytest.raises(ValueError, match="group must contain"):
        build_design_matrix(data, COVARIATES)


def test_build_design_matrix_rejects_missing_covariate_values():
    data = _make_sample()
    data.loc[3, "age"] = np.nan

    with pytest.raises(ValueError, match="missing values"):
        build_design_matrix(data, COVARIATES)


def test_fit_ancova_matches_statsmodels_formula():
    data = _make_sample(group_shift=0.5)
    design = build_design_matrix(data, COVARIATES)

    result = fit_ancova(data["fc"], design)
    reference = smf.ols(
        "fc ~ C(group, Treatment('nonusers')) + age + C(sex) + mean_fd", data=data
    ).fit()
    term = "C(group, Treatment('nonusers'))[T.users]"

    assert result["ancova_beta"] == pytest.approx(reference.params[term])
    assert result["ancova_t"] == pytest.approx(reference.tvalues[term])
    assert result["ancova_p"] == pytest.approx(reference.pvalues[term])


def test_fit_ancova_one_sided_is_half_two_sided_for_positive_t():
    data = _make_sample(group_shift=0.8)
    design = build_design_matrix(data, COVARIATES)

    two_sided = fit_ancova(data["fc"], design, "two-sided")
    greater = fit_ancova(data["fc"], design, "greater")

    assert two_sided["ancova_t"] > 0
    assert greater["ancova_p"] == pytest.approx(two_sided["ancova_p"] / 2)


def test_fit_ancova_rejects_less_alternative():
    data = _make_sample()
    design = build_design_matrix(data, COVARIATES)

    with pytest.raises(ValueError, match="alternative"):
        fit_ancova(data["fc"], design, "less")


def test_permutation_pvalue_detects_large_effect():
    data = _make_sample(group_shift=1.5)
    design = build_design_matrix(data, COVARIATES)

    p = permutation_pvalue(data["fc"], design, n_permutations=2000, random_seed=42)

    assert p < 0.01


def test_permutation_pvalue_close_to_parametric_under_null():
    data = _make_sample(group_shift=0.0, seed=3)
    design = build_design_matrix(data, COVARIATES)

    p_perm = permutation_pvalue(data["fc"], design, n_permutations=5000, random_seed=42)
    p_ancova = fit_ancova(data["fc"], design)["ancova_p"]

    assert p_perm == pytest.approx(p_ancova, abs=0.05)


def test_permutation_pvalue_is_reproducible_with_seed():
    data = _make_sample(group_shift=0.3)
    design = build_design_matrix(data, COVARIATES)

    p1 = permutation_pvalue(data["fc"], design, n_permutations=500, random_seed=7)
    p2 = permutation_pvalue(data["fc"], design, n_permutations=500, random_seed=7)

    assert p1 == p2


def test_permutation_pvalue_never_zero():
    data = _make_sample(group_shift=5.0)
    design = build_design_matrix(data, COVARIATES)

    p = permutation_pvalue(data["fc"], design, n_permutations=100, random_seed=0)

    assert p == pytest.approx(1 / 101)


def test_cohens_d_ci_matches_pingouin_and_brackets_d():
    rng = np.random.default_rng(1)
    users, nonusers = rng.normal(0.5, 1, 30), rng.normal(0, 1, 32)

    result = cohens_d_ci(users, nonusers)

    assert result["cohens_d"] == pytest.approx(pg.compute_effsize(users, nonusers))
    assert result["d_ci_low"] < result["cohens_d"] < result["d_ci_high"]


def test_jzs_bayes_factors_one_key_per_prior_and_wider_prior_favours_null():
    rng = np.random.default_rng(2)
    users, nonusers = rng.normal(0, 1, 30), rng.normal(0, 1, 32)

    result = jzs_bayes_factors(users, nonusers, PRIORS)

    assert list(result) == ["bf10_r0.3", "bf10_r0.5", "bf10_r0.7071", "bf10_r1"]
    # under no effect, BF10 shrinks as the prior on effect size widens
    assert result["bf10_r1"] < result["bf10_r0.3"]


def test_jzs_bayes_factors_matches_pingouin_ttest():
    rng = np.random.default_rng(4)
    users, nonusers = rng.normal(0.6, 1, 30), rng.normal(0, 1, 32)

    result = jzs_bayes_factors(users, nonusers, [0.7071])
    reference = pg.ttest(users, nonusers, correction=False)

    assert result["bf10_r0.7071"] == pytest.approx(
        float(reference["BF10"].iloc[0]), rel=1e-3
    )


def test_tost_equivalence_small_difference_large_n_is_equivalent():
    rng = np.random.default_rng(5)
    users, nonusers = rng.normal(0.0, 1, 400), rng.normal(0.02, 1, 400)

    assert tost_equivalence(users, nonusers, sesoi_d=0.5) < 0.05


def test_tost_equivalence_large_difference_is_not_equivalent():
    rng = np.random.default_rng(6)
    users, nonusers = rng.normal(1.0, 1, 30), rng.normal(0.0, 1, 32)

    assert tost_equivalence(users, nonusers, sesoi_d=0.5) > 0.05


def test_compare_groups_returns_full_report():
    data = _make_sample(group_shift=0.5)

    result = compare_groups(
        data, "fc", COVARIATES, PRIORS, n_permutations=200, random_seed=42
    )

    expected_keys = {
        "outcome", "alternative", "n_users", "n_nonusers", "mean_users", "mean_nonusers",
        "ancova_beta", "ancova_t", "ancova_df", "ancova_p", "perm_p",
        "cohens_d", "d_ci_low", "d_ci_high",
        "bf10_r0.3", "bf10_r0.5", "bf10_r0.7071", "bf10_r1", "tost_p",
    }  # fmt: skip
    assert set(result) == expected_keys
    assert (result["n_users"], result["n_nonusers"]) == (30, 30)
    assert result["ancova_df"] == 60 - 5


def test_compare_groups_rejects_missing_outcome():
    data = _make_sample()
    data.loc[0, "fc"] = np.nan

    with pytest.raises(ValueError, match="missing values"):
        compare_groups(data, "fc", COVARIATES, PRIORS, n_permutations=10)


def test_fdr_correct_matches_benjamini_hochberg_by_hand():
    p_values = [0.01, 0.04, 0.03]

    adjusted = fdr_correct(p_values)

    # sorted p: 0.01, 0.03, 0.04 -> 0.01*3/1, 0.03*3/2, 0.04*3/3 -> 0.03, 0.045, 0.04
    # monotone step-up: 0.03, 0.04, 0.04; back in input order:
    np.testing.assert_allclose(adjusted, [0.03, 0.04, 0.04])


def test_fdr_correct_single_test_unchanged():
    np.testing.assert_allclose(fdr_correct([0.02]), [0.02])


def test_t_based_bf_uses_student_t():
    """The BF must be built from the pooled-variance t, as in pingouin.ttest."""
    rng = np.random.default_rng(8)
    users, nonusers = rng.normal(0.4, 1.0, 30), rng.normal(0, 2.0, 32)
    t_student = stats.ttest_ind(users, nonusers, equal_var=True).statistic

    bf = jzs_bayes_factors(users, nonusers, [0.7071])["bf10_r0.7071"]

    assert bf == pytest.approx(
        float(pg.bayesfactor_ttest(t_student, 30, 32, r=0.7071)), rel=1e-6
    )


def test_compare_family_adds_fdr_columns_and_respects_alternatives():
    data = _make_sample(group_shift=0.6)
    data["fc2"] = data["fc"] + np.random.default_rng(9).normal(0, 1, len(data))

    family = compare_family(
        data,
        ["fc", "fc2"],
        COVARIATES,
        PRIORS,
        n_permutations=200,
        alternatives={"fc2": "greater"},
        random_seed=42,
    )

    assert list(family.index) == ["fc", "fc2"]
    assert list(family["alternative"]) == ["two-sided", "greater"]
    np.testing.assert_allclose(family["ancova_p_fdr"], fdr_correct(family["ancova_p"]))
    np.testing.assert_allclose(family["perm_p_fdr"], fdr_correct(family["perm_p"]))


@pytest.mark.parametrize("r", PRIORS)
@pytest.mark.parametrize("shift", [0.0, 0.4, 1.0])
def test_two_sided_bf_matches_pingouin_across_priors(r, shift):
    rng = np.random.default_rng(10)
    users, nonusers = rng.normal(shift, 1, 30), rng.normal(0, 1, 32)
    t_value = stats.ttest_ind(users, nonusers).statistic

    bf = jzs_bayes_factors(users, nonusers, [r])[f"bf10_r{r:g}"]

    assert bf == pytest.approx(
        float(pg.bayesfactor_ttest(t_value, 30, 32, r=r)), rel=1e-4
    )


def test_directional_bf_favours_predicted_direction():
    rng = np.random.default_rng(11)
    users, nonusers = rng.normal(0.5, 1, 30), rng.normal(0, 1, 32)

    two_sided = jzs_bayes_factors(users, nonusers, [0.7071])["bf10_r0.7071"]
    greater = jzs_bayes_factors(users, nonusers, [0.7071], "greater")["bf10_r0.7071"]
    wrong_way = jzs_bayes_factors(nonusers, users, [0.7071], "greater")["bf10_r0.7071"]

    assert greater > two_sided > wrong_way


def test_directional_bfs_of_both_signs_sum_to_twice_two_sided():
    """BF(δ>0) + BF(δ<0) = 2·BF(δ≠0) exactly, since the half-Cauchy halves split the prior."""
    rng = np.random.default_rng(12)
    users, nonusers = rng.normal(0.3, 1, 30), rng.normal(0, 1, 32)

    two_sided = jzs_bayes_factors(users, nonusers, [0.5])["bf10_r0.5"]
    positive = jzs_bayes_factors(users, nonusers, [0.5], "greater")["bf10_r0.5"]
    negative = jzs_bayes_factors(nonusers, users, [0.5], "greater")["bf10_r0.5"]

    assert positive + negative == pytest.approx(2 * two_sided, rel=1e-6)


def test_correlate_family_spearman_partial_and_fdr():
    rng = np.random.default_rng(3)
    n = 40
    behaviour = rng.normal(size=n)
    data = pd.DataFrame(
        {
            "fc1": behaviour + rng.normal(scale=0.5, size=n),
            "fc2": rng.normal(size=n),
            "dose": behaviour,
            "age": rng.integers(20, 50, size=n),
            "sex": rng.choice(["F", "M"], size=n),
        }
    )
    data.loc[0, "dose"] = np.nan
    family = correlate_family(data, ["fc1", "fc2"], ["dose"], ["age", "sex"])
    assert list(family["fc"]) == ["fc1", "fc2"]
    assert (family["n"] == n - 1).all()
    expected_rho = stats.spearmanr(data["fc1"][1:], data["dose"][1:])[0]
    assert family.loc[0, "rho"] == pytest.approx(expected_rho)
    assert family.loc[0, "p_fdr"] < 0.05 < family.loc[1, "p_fdr"]
    assert (family["p_fdr"] >= family["p"]).all()


def _outlier_sample(n=40, seed=5):
    """Fake cohort with one outlying outcome (sub-07)."""
    rng = np.random.default_rng(seed)
    data = pd.DataFrame(
        {
            "sub": [f"sub-{i:02d}" for i in range(n)],
            "group": ["users", "nonusers"] * (n // 2),
            "age": rng.integers(20, 50, size=n),
            "sex": rng.choice(["F", "M"], size=n),
            "mean_fd": rng.uniform(0.05, 0.2, size=n),
            "y": rng.normal(scale=0.1, size=n),
        }
    )
    data.loc[7, "y"] = 2.0
    return data


def test_influential_subjects_flags_large_residual():
    data = _outlier_sample()
    assert influential_subjects(data, "y", COVARIATES) == ["sub-07"]
    assert influential_subjects(data.drop(index=7), "y", COVARIATES) == []


def test_studentised_residuals_match_formula_and_rule():
    data = _outlier_sample()
    residuals = studentised_residuals(data, "y", COVARIATES)
    assert list(residuals.index) == list(data["sub"])
    # by hand: e_i / sqrt(s^2 (1 - h_ii)), s^2 = e'e / (n - k), h = diag of the hat matrix
    x = build_design_matrix(data, COVARIATES).to_numpy(dtype=float)
    y = data["y"].to_numpy(dtype=float)
    e = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    h = np.einsum("ij,jk,ik->i", x, np.linalg.inv(x.T @ x), x)
    s2 = e @ e / (len(y) - x.shape[1])
    assert residuals.to_numpy() == pytest.approx(e / np.sqrt(s2 * (1 - h)))
    # the residuals behind the registered rule
    flagged = residuals.index[residuals.abs() > 3.5].tolist()
    assert flagged == influential_subjects(data, "y", COVARIATES) == ["sub-07"]


def test_power_and_detectable_effect_are_inverse():
    # G*Power, two-tailed two-sample t-test, n = 33 and 34: power 0.52 at d = 0.5
    assert power_two_sample(0.5, 33, 34) == pytest.approx(0.5223, abs=1e-4)
    d = detectable_effect(33, 34, power=0.8)
    assert power_two_sample(d, 33, 34) == pytest.approx(0.8, abs=1e-6)
    assert detectable_effect(32, 32) > d  # fewer participants, larger detectable effect
