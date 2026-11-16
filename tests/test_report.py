import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd
import pytest
from matplotlib.figure import Figure

from psychedelics_rs_fc import report


def stats_frame():
    return pd.DataFrame(
        {
            "alternative": ["two-sided", "greater"],
            "mean_users": [0.33, 0.19],
            "mean_nonusers": [0.24, 0.20],
            "cohens_d": [0.68, -0.06],
            "d_ci_low": [0.17, -0.56],
            "d_ci_high": [1.19, 0.44],
            "ancova_p": [0.0005, 0.581],
            "ancova_p_fdr": [0.043, 0.977],
            "perm_p": [0.008, 0.593],
            "bf10_r0.7071": [5.0, 0.25],
            "tost_p": [0.763, 0.043],
        },
        index=pd.Index(["mPFC", "h4b"], name="outcome"),
    )


def test_results_table_formats_rows():
    table = report.results_table(stats_frame())
    assert list(table["Test"]) == ["H3 mPFC", "H4b putamen–SMN_B"]
    assert list(table["Tail"]) == ["two", "one"]
    assert table.loc[0, "d [95% CI]"] == "0.68 [0.17, 1.19]"
    assert table.loc[0, "ANCOVA p"] == "< .001"
    assert table.loc[1, "BF01"] == "4.00"


def test_read_family_stats_skips_sensitivity_files(tmp_path):
    stats = stats_frame()
    stats.iloc[[0]].to_csv(tmp_path / "group_seed-mPFC_desc-roi_stats.tsv", sep="\t")
    stats.iloc[[1]].to_csv(tmp_path / "group_desc-h3overlap_stats.tsv", sep="\t")
    assert list(report.read_family_stats(tmp_path).index) == ["mPFC"]


def test_read_family_stats_raises_when_empty(tmp_path):
    with pytest.raises(FileNotFoundError):
        report.read_family_stats(tmp_path)


def test_plots_return_figures():
    rng = np.random.default_rng(0)
    data = pd.DataFrame(
        {
            "group": ["users"] * 10 + ["nonusers"] * 10,
            "mPFC": rng.normal(size=20),
        }
    )
    stats = stats_frame()
    assert isinstance(report.plot_group_values(data, ["mPFC"], stats=stats), Figure)
    forest = stats.reset_index().assign(label=lambda d: d["outcome"])
    assert isinstance(report.plot_forest(forest), Figure)
    family = pd.DataFrame(
        {
            "fc": ["h1a", "h1a"],
            "behaviour": ["piq_amp", "piq_gap"],
            "rho": [0.2, -0.4],
            "p_fdr": [0.5, 0.04],
        }
    )
    assert isinstance(report.plot_correlation_grid(family), Figure)


def test_plot_overview_returns_figure():
    stats = stats_frame().rename(index={"h4b": "h4a"})
    assert isinstance(report.plot_overview(stats), Figure)


def test_h3_target_effects_reads_grid(tmp_path):
    pairs = [
        (seed, target)
        for seed in report.H3_SEEDS
        for target in report.H3_TARGET_LABELS
        if (seed, target) != ("amygdala", "amygdala")
    ]
    rows = [
        {"seed": s, "target": t, "cohens_d": 0.1 * i} for i, (s, t) in enumerate(pairs)
    ]
    (tmp_path / "reporting").mkdir()
    pd.DataFrame(rows).to_csv(
        tmp_path / "reporting" / "h3_target_effects.tsv", sep="\t", index=False
    )
    grid = report.h3_target_effects(tmp_path)
    assert list(grid.index) == report.H3_SEEDS
    assert list(grid.columns) == list(report.H3_TARGET_LABELS)
    assert np.isnan(grid.loc["amygdala", "amygdala"])
    assert int(grid.notna().sum().sum()) == len(rows)


def test_plot_h3_figure_returns_figure():
    rng = np.random.default_rng(1)
    values = pd.DataFrame(
        {"group": ["users"] * 8 + ["nonusers"] * 8}
        | {seed: rng.normal(size=16) for seed in report.H3_SEEDS}
    )
    stats = pd.DataFrame(
        {"cohens_d": 0.5, "ancova_p_fdr": [0.04, 0.5, 0.5, 0.04, 0.04]},
        index=report.H3_SEEDS,
    )
    surface, coronal = np.ones((60, 90, 4)), np.ones((70, 60, 4))
    brains = {seed: [surface, surface, coronal] for seed in report.H3_SEEDS}
    assert isinstance(report.plot_h3_figure(values, stats, brains), Figure)


def test_significance_stars():
    assert [report.significance_stars(p) for p in (0.2, 0.04, 0.009, 0.0001)] == [
        "",
        "*",
        "**",
        "***",
    ]
