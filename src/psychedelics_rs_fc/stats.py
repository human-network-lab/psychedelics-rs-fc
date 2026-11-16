"""Group comparison statistics for the confirmatory hypotheses (preregistration §3, §4.4).

Every confirmatory test (H1-H4) goes through `compare_groups`, which reports
in one row what the preregistration asks for:

- ANCOVA (outcome ~ group + age + sex + mean FD) — primary test
- permutation test of the same ANCOVA group effect (10,000 permutations) —
  sensitivity analysis
- Cohen's d with 95% CI, JZS Bayes factors over the prior-width robustness
  range, and TOST equivalence against SESOI d = 0.5

Effect sizes, Bayes factors and TOST use the unadjusted group difference
(users vs. non-users); only the ANCOVA and permutation p-values are
covariate-adjusted. Positive effects mean users > non-users throughout.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pingouin as pg
import statsmodels.api as sm
from scipy import stats
from scipy.integrate import quad
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.power import TTestIndPower

GROUP_TREATED = "users"
GROUP_REFERENCE = "nonusers"
ALTERNATIVES = ("two-sided", "greater")


def build_design_matrix(data: pd.DataFrame, covariates: list[str]) -> pd.DataFrame:
    """ANCOVA design matrix: intercept, group indicator, then covariates.

    Parameters
    ----------
    data : pd.DataFrame
        One row per subject with a ``group`` column (``"users"`` /
        ``"nonusers"``) and every column named in ``covariates``. A ``sex``
        covariate is dummy-coded (first level alphabetically is the
        reference); all other covariates are used as numbers.
    covariates : list of str
        Covariate column names, e.g. ``["age", "sex", "mean_fd"]``.

    Returns
    -------
    pd.DataFrame
        Columns ``const``, ``group_users``, then one column per covariate
        (``sex`` becomes ``sex_<level>``), indexed like ``data``.

    Raises
    ------
    ValueError
        If ``group`` holds anything other than the two expected labels, or a
        covariate column is missing or has missing values.
    """
    groups = set(data["group"].unique())
    if groups != {GROUP_TREATED, GROUP_REFERENCE}:
        raise ValueError(
            f"group must contain exactly {GROUP_TREATED!r} and {GROUP_REFERENCE!r}, "
            f"got {sorted(groups)}"
        )
    missing = [c for c in covariates if c not in data.columns]
    if missing:
        raise ValueError(f"covariate column(s) not in data: {missing}")
    if data[covariates].isna().any().any():
        raise ValueError("covariates contain missing values")

    design = pd.DataFrame(index=data.index)
    design["const"] = 1.0
    design["group_users"] = (data["group"] == GROUP_TREATED).astype(float)
    for covariate in covariates:
        if covariate == "sex":
            dummies = pd.get_dummies(
                data["sex"], prefix="sex", drop_first=True, dtype=float
            )
            design = design.join(dummies)
        else:
            design[covariate] = data[covariate].astype(float)
    return design


def fit_ancova(
    outcome: pd.Series, design: pd.DataFrame, alternative: str = "two-sided"
) -> dict:
    """OLS fit of the ANCOVA model; returns the group effect and its test.

    Parameters
    ----------
    outcome : pd.Series
        Dependent variable (e.g. mean Fisher-z FC), indexed like ``design``.
    design : pd.DataFrame
        Output of `build_design_matrix`.
    alternative : {"two-sided", "greater"}
        ``"greater"`` tests users > non-users (one-tailed).

    Returns
    -------
    dict
        ``ancova_beta`` (adjusted group difference), ``ancova_t``,
        ``ancova_df`` (residual degrees of freedom) and ``ancova_p``.

    Raises
    ------
    ValueError
        If ``alternative`` is not supported.
    """
    _check_alternative(alternative)
    model = sm.OLS(outcome.to_numpy(dtype=float), design.to_numpy(dtype=float)).fit()
    group_idx = design.columns.get_loc("group_users")
    t_value = float(model.tvalues[group_idx])
    df_resid = float(model.df_resid)
    return {
        "ancova_beta": float(model.params[group_idx]),
        "ancova_t": t_value,
        "ancova_df": df_resid,
        "ancova_p": _t_to_p(t_value, df_resid, alternative),
    }


def influential_subjects(
    data: pd.DataFrame, outcome: str, covariates: list[str], threshold: float = 3.5
) -> list[str]:
    """Subjects whose standardised ANCOVA residual exceeds ``threshold`` in magnitude.

    Registered rule (OSF 28mjc, data inclusion and exclusion): influential
    observations are identified by standardised residuals from the ANCOVA,
    |z| > 3.5. Residuals are internally studentised (each residual divided by
    its estimated standard error, which accounts for leverage).

    Parameters
    ----------
    data : pd.DataFrame
        One row per subject with ``sub``, ``group``, covariates and ``outcome``.
    outcome : str
        Dependent variable.
    covariates : list of str
        As in the confirmatory model, e.g. ``["age", "sex", "mean_fd"]``.
    threshold : float, optional
        Absolute standardised residual above which a subject is flagged.

    Returns
    -------
    list of str
        Subject IDs, in data order.
    """
    design = build_design_matrix(data, covariates)
    model = sm.OLS(
        data[outcome].to_numpy(dtype=float), design.to_numpy(dtype=float)
    ).fit()
    residuals = model.get_influence().resid_studentized_internal
    return data.loc[np.abs(residuals) > threshold, "sub"].tolist()


def studentised_residuals(
    data: pd.DataFrame, outcome: str, covariates: list[str]
) -> pd.Series:
    """Internally studentised residuals of the ANCOVA, one per subject.

    The quantity the registered influential-observation rule looks at
    (`influential_subjects`, |z| > 3.5), returned for every subject so that
    the largest residual of each confirmatory test can be reported
    (``scripts/60_reporting/64_influential_residuals.py``).

    Parameters
    ----------
    data : pd.DataFrame
        One row per subject with ``sub``, ``group``, covariates and ``outcome``.
    outcome : str
        Dependent variable.
    covariates : list of str
        As in the confirmatory model, e.g. ``["age", "sex", "mean_fd"]``.

    Returns
    -------
    pd.Series
        Residuals named ``residual``, indexed by ``sub`` in data order.
    """
    design = build_design_matrix(data, covariates)
    model = sm.OLS(
        data[outcome].to_numpy(dtype=float), design.to_numpy(dtype=float)
    ).fit()
    residuals = model.get_influence().resid_studentized_internal
    return pd.Series(residuals, index=data["sub"].to_numpy(), name="residual")


def permutation_pvalue(
    outcome: pd.Series,
    design: pd.DataFrame,
    n_permutations: int = 10000,
    alternative: str = "two-sided",
    random_seed: int | None = None,
) -> float:
    """Permutation p-value for the ANCOVA group effect.

    Group labels are shuffled across subjects (covariates stay with their
    subject), the ANCOVA is refitted, and the observed group t is compared
    with the permutation distribution: p = (k + 1) / (n_permutations + 1).
    Written with plain numpy least squares rather than refitting statsmodels
    10,000 times, purely for speed; `fit_ancova` gives the identical t.

    Parameters
    ----------
    outcome : pd.Series
        Dependent variable, indexed like ``design``.
    design : pd.DataFrame
        Output of `build_design_matrix`.
    n_permutations : int, optional
        Number of label permutations (default 10,000, per §3).
    alternative : {"two-sided", "greater"}
        ``"greater"`` counts permutations with t >= observed t.
    random_seed : int or None, optional
        Seed for the permutation generator (``statistics.random_seed``).

    Returns
    -------
    float
        Permutation p-value.

    Raises
    ------
    ValueError
        If ``alternative`` is not supported or ``n_permutations`` < 1.
    """
    _check_alternative(alternative)
    if n_permutations < 1:
        raise ValueError(f"n_permutations must be >= 1, got {n_permutations}")

    y = outcome.to_numpy(dtype=float)
    x = design.to_numpy(dtype=float)
    group_idx = design.columns.get_loc("group_users")
    t_observed = _group_t(y, x, group_idx)

    rng = np.random.default_rng(random_seed)
    x_perm = x.copy()
    t_null = np.empty(n_permutations)
    for i in range(n_permutations):
        x_perm[:, group_idx] = rng.permutation(x[:, group_idx])
        t_null[i] = _group_t(y, x_perm, group_idx)

    if alternative == "greater":
        n_extreme = np.sum(t_null >= t_observed)
    else:
        n_extreme = np.sum(np.abs(t_null) >= abs(t_observed))
    return float((n_extreme + 1) / (n_permutations + 1))


def cohens_d_ci(
    users: np.ndarray, nonusers: np.ndarray, confidence: float = 0.95
) -> dict:
    """Cohen's d (users − non-users, pooled SD) with its confidence interval.

    Parameters
    ----------
    users, nonusers : np.ndarray
        Outcome values per group.
    confidence : float, optional
        Confidence level of the interval (default 0.95).

    Returns
    -------
    dict
        ``cohens_d``, ``d_ci_low``, ``d_ci_high``.
    """
    d = float(pg.compute_effsize(users, nonusers, paired=False, eftype="cohen"))
    ci_low, ci_high = pg.compute_esci(
        stat=d,
        nx=len(users),
        ny=len(nonusers),
        eftype="cohen",
        confidence=confidence,
        decimals=6,  # pingouin rounds to 2 decimals by default
    )
    return {"cohens_d": d, "d_ci_low": float(ci_low), "d_ci_high": float(ci_high)}


def jzs_bayes_factors(
    users: np.ndarray,
    nonusers: np.ndarray,
    prior_widths: list[float],
    alternative: str = "two-sided",
) -> dict:
    """JZS Bayes factors BF₁₀ for the two-sample difference, one per prior width.

    Computed by integrating the noncentral-t likelihood of the observed t over
    a Cauchy(0, r) prior on δ (Rouder et al., 2009); the directional version
    uses the half-Cauchy on δ > 0 (Morey & Wagenmakers, 2014). Written here
    because pingouin ≥ 0.6 only supports the two-sided BF; the two-sided
    result matches `pingouin.bayesfactor_ttest` (see tests).

    Parameters
    ----------
    users, nonusers : np.ndarray
        Outcome values per group.
    prior_widths : list of float
        Cauchy prior scales r (preregistration: 0.3, 0.5, √2/2, 1.0).
    alternative : {"two-sided", "greater"}
        ``"greater"`` gives the directional BF for users > non-users.

    Returns
    -------
    dict
        ``bf10_r<r>`` for each prior width, e.g. ``bf10_r0.7071``.

    Raises
    ------
    ValueError
        If ``alternative`` is not supported.
    """
    _check_alternative(alternative)
    t_value = float(stats.ttest_ind(users, nonusers, equal_var=True).statistic)
    return {
        f"bf10_r{r:g}": _jzs_bf10(t_value, len(users), len(nonusers), r, alternative)
        for r in prior_widths
    }


def tost_equivalence(
    users: np.ndarray, nonusers: np.ndarray, sesoi_d: float = 0.5
) -> float:
    """TOST p-value for equivalence within ±SESOI (given in Cohen's d units).

    The bound is converted to raw units with the pooled SD, so the test asks
    whether the true difference lies inside ±``sesoi_d`` pooled SDs.

    Parameters
    ----------
    users, nonusers : np.ndarray
        Outcome values per group.
    sesoi_d : float, optional
        Smallest effect size of interest in d units (default 0.5).

    Returns
    -------
    float
        TOST p-value (the larger of the two one-sided p-values).
    """
    n_users, n_nonusers = len(users), len(nonusers)
    pooled_sd = np.sqrt(
        (
            (n_users - 1) * np.var(users, ddof=1)
            + (n_nonusers - 1) * np.var(nonusers, ddof=1)
        )
        / (n_users + n_nonusers - 2)
    )
    result = pg.tost(users, nonusers, bound=sesoi_d * pooled_sd, paired=False)
    return float(result["pval"].iloc[0])


def power_two_sample(
    d: float, n_users: int, n_nonusers: int, alpha: float = 0.05
) -> float:
    """Power of a two-tailed two-sample t-test to detect Cohen's ``d``.

    Parameters
    ----------
    d : float
        Effect size (Cohen's d).
    n_users, n_nonusers : int
        Group sizes.
    alpha : float, optional
        Two-tailed significance level (default 0.05).

    Returns
    -------
    float
        Power (0-1).
    """
    return float(
        TTestIndPower().power(
            effect_size=d, nobs1=n_users, ratio=n_nonusers / n_users, alpha=alpha
        )
    )


def detectable_effect(
    n_users: int, n_nonusers: int, power: float = 0.8, alpha: float = 0.05
) -> float:
    """Smallest Cohen's d a two-tailed two-sample t-test detects with ``power``.

    Parameters
    ----------
    n_users, n_nonusers : int
        Group sizes.
    power : float, optional
        Target power (default 0.8).
    alpha : float, optional
        Two-tailed significance level (default 0.05).

    Returns
    -------
    float
        Effect size (Cohen's d), unrounded.
    """
    return float(
        TTestIndPower().solve_power(
            nobs1=n_users, ratio=n_nonusers / n_users, alpha=alpha, power=power
        )
    )


def compare_groups(
    data: pd.DataFrame,
    outcome: str,
    covariates: list[str],
    prior_widths: list[float],
    sesoi_d: float = 0.5,
    n_permutations: int = 10000,
    alternative: str = "two-sided",
    random_seed: int | None = None,
) -> dict:
    """Full preregistered report for one confirmatory outcome.

    Parameters
    ----------
    data : pd.DataFrame
        One row per subject with ``group``, the ``outcome`` column and all
        ``covariates``.
    outcome : str
        Name of the outcome column.
    covariates : list of str
        ANCOVA covariates (preregistration: age, sex, mean FD).
    prior_widths : list of float
        JZS prior scales for the Bayes factor robustness range.
    sesoi_d : float, optional
        TOST equivalence bound in d units (default 0.5).
    n_permutations : int, optional
        Permutations for the sensitivity test (default 10,000).
    alternative : {"two-sided", "greater"}
        Applied to ANCOVA, permutation and Bayes factor alike.
    random_seed : int or None, optional
        Seed for the permutation test.

    Returns
    -------
    dict
        ``outcome``, ``alternative``, group sizes and means, then the keys of
        `fit_ancova`, ``perm_p``, `cohens_d_ci`, `jzs_bayes_factors` and
        ``tost_p``. FDR correction is applied afterwards across a family
        with `fdr_correct`.

    Raises
    ------
    ValueError
        If ``outcome`` has missing values or ``alternative`` is unsupported.
    """
    _check_alternative(alternative)
    if data[outcome].isna().any():
        raise ValueError(f"outcome {outcome!r} has missing values")

    design = build_design_matrix(data, covariates)
    y = data[outcome]
    users = y[data["group"] == GROUP_TREATED].to_numpy(dtype=float)
    nonusers = y[data["group"] == GROUP_REFERENCE].to_numpy(dtype=float)

    return {
        "outcome": outcome,
        "alternative": alternative,
        "n_users": len(users),
        "n_nonusers": len(nonusers),
        "mean_users": float(users.mean()),
        "mean_nonusers": float(nonusers.mean()),
        **fit_ancova(y, design, alternative),
        "perm_p": permutation_pvalue(
            y, design, n_permutations, alternative, random_seed
        ),
        **cohens_d_ci(users, nonusers),
        **jzs_bayes_factors(users, nonusers, prior_widths, alternative),
        "tost_p": tost_equivalence(users, nonusers, sesoi_d),
    }


def fdr_correct(p_values: list[float] | np.ndarray, alpha: float = 0.05) -> np.ndarray:
    """Benjamini-Hochberg FDR-adjusted p-values within one hypothesis family.

    Parameters
    ----------
    p_values : array-like of float
        Uncorrected p-values of one family (e.g. {H1a, H1b}).
    alpha : float, optional
        Family-wise FDR level (default 0.05).

    Returns
    -------
    np.ndarray
        Adjusted p-values, in input order.
    """
    _, p_adjusted, _, _ = multipletests(
        np.asarray(p_values, dtype=float), alpha, "fdr_bh"
    )
    return p_adjusted


def compare_family(
    data: pd.DataFrame,
    outcomes: list[str],
    covariates: list[str],
    prior_widths: list[float],
    sesoi_d: float = 0.5,
    n_permutations: int = 10000,
    alternatives: dict[str, str] | None = None,
    random_seed: int | None = None,
) -> pd.DataFrame:
    """`compare_groups` for every outcome of one family, with FDR across the family.

    Parameters
    ----------
    data : pd.DataFrame
        One row per subject with ``group``, covariates and every outcome column.
    outcomes : list of str
        Outcome columns forming one FDR family (e.g. ``["h1a", "h1b"]``).
    covariates, prior_widths, sesoi_d, n_permutations, random_seed
        Passed to `compare_groups`.
    alternatives : dict, optional
        Per-outcome ``alternative``; outcomes not listed are two-sided.

    Returns
    -------
    pd.DataFrame
        One row per outcome (index ``outcome``) with all `compare_groups`
        columns plus ``ancova_p_fdr`` and ``perm_p_fdr``.
    """
    alternatives = alternatives or {}
    rows = [
        compare_groups(
            data,
            outcome,
            covariates,
            prior_widths,
            sesoi_d,
            n_permutations,
            alternatives.get(outcome, "two-sided"),
            random_seed,
        )
        for outcome in outcomes
    ]
    family = pd.DataFrame(rows).set_index("outcome")
    family["ancova_p_fdr"] = fdr_correct(family["ancova_p"])
    family["perm_p_fdr"] = fdr_correct(family["perm_p"])
    return family


def _check_alternative(alternative: str) -> None:
    """Raise if ``alternative`` is not one the preregistration uses."""
    if alternative not in ALTERNATIVES:
        raise ValueError(
            f"alternative must be one of {ALTERNATIVES}, got {alternative!r}"
        )


def _jzs_bf10(t_value: float, nx: int, ny: int, r: float, alternative: str) -> float:
    """Two-sample JZS BF₁₀ (two-sided, or directional δ > 0) by numerical integration."""
    df = nx + ny - 2
    sqrt_n_eff = np.sqrt(nx * ny / (nx + ny))

    def likelihood_times_prior(delta: float) -> float:
        return stats.nct.pdf(t_value, df, delta * sqrt_n_eff) * stats.cauchy.pdf(
            delta, scale=r
        )

    upper = quad(likelihood_times_prior, 0, np.inf)[0]
    if alternative == "greater":
        marginal = 2 * upper  # half-Cauchy prior has twice the density on δ > 0
    else:
        marginal = quad(likelihood_times_prior, -np.inf, 0)[0] + upper
    return float(marginal / stats.t.pdf(t_value, df))


def _t_to_p(t_value: float, df: float, alternative: str) -> float:
    """p-value of a t statistic, two-sided or upper-tailed."""
    if alternative == "greater":
        return float(stats.t.sf(t_value, df))
    return float(2 * stats.t.sf(abs(t_value), df))


def _group_t(y: np.ndarray, x: np.ndarray, group_idx: int) -> float:
    """t statistic of one OLS coefficient (numpy only, for the permutation loop)."""
    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ x.T @ y
    residuals = y - x @ beta
    sigma2 = residuals @ residuals / (len(y) - x.shape[1])
    return float(beta[group_idx] / np.sqrt(sigma2 * xtx_inv[group_idx, group_idx]))


def correlate_family(
    data: pd.DataFrame,
    fc_columns: list[str],
    behaviour_columns: list[str],
    covariates: list[str],
) -> pd.DataFrame:
    """Spearman correlations between FC and behaviour, with FDR across the family.

    Brain-behaviour associations (E3-E4; preregistration §4.5): every pair of
    one FC column and one behavioural column, Spearman's rho (primary, as
    registered) and partial Spearman's rho controlling for ``covariates``.
    Subjects missing either variable are dropped pairwise.

    Parameters
    ----------
    data : pd.DataFrame
        One row per subject with every listed column; ``sex`` is coded
        numerically for the partial correlation.
    fc_columns, behaviour_columns : list of str
        Columns crossed into the family.
    covariates : list of str
        Covariates of the partial correlation (e.g. ``["age", "sex", "mean_fd"]``).

    Returns
    -------
    pd.DataFrame
        One row per pair: ``fc``, ``behaviour``, ``n``, ``rho``, ``p``,
        ``partial_rho``, ``partial_p``, ``p_fdr`` and ``partial_p_fdr``
        (Benjamini-Hochberg over all pairs).
    """
    numeric = data.copy()
    if "sex" in covariates:
        numeric["sex"] = pd.Categorical(numeric["sex"]).codes
    rows = []
    for fc_col in fc_columns:
        for beh_col in behaviour_columns:
            pair = numeric[[fc_col, beh_col, *covariates]].dropna()
            rho, p = stats.spearmanr(pair[fc_col], pair[beh_col])
            partial = pg.partial_corr(
                pair, x=fc_col, y=beh_col, covar=covariates, method="spearman"
            )
            rows.append(
                {
                    "fc": fc_col,
                    "behaviour": beh_col,
                    "n": len(pair),
                    "rho": float(rho),
                    "p": float(p),
                    "partial_rho": float(partial["r"].iloc[0]),
                    "partial_p": float(partial["p_val"].iloc[0]),
                }
            )
    family = pd.DataFrame(rows)
    family["p_fdr"] = fdr_correct(family["p"])
    family["partial_p_fdr"] = fdr_correct(family["partial_p"])
    return family
