"""Tables and figures for the results notebooks (notebooks/01-10).

Notebooks only read what the scripts wrote to ``outputs/`` and present it as
in the manuscript; nothing here recomputes a statistic. Figures go to
``reports/figures`` (SVG and PNG), tables to ``reports/tables`` (TSV).

Colours: two groups from a colour-vision-deficiency-validated categorical
palette (teal/purple: CVD ΔE 25.6, normal-vision ΔE 36.1), and a blue-red
diverging map with a grey midpoint for effect sizes and correlations, whose
ends differ from the group colours.
"""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.transforms import blended_transform_factory

from psychedelics_rs_fc.config import load_config

GROUP_ORDER = ["nonusers", "users"]
GROUP_LABELS = {"nonusers": "Non-users", "users": "Users"}
GROUP_COLORS = {"nonusers": "#1baf7a", "users": "#7b3294"}
INK = "#0b0b0b"
INK_SECONDARY = "#52514e"
GRID = "#e4e3df"
# Effect sizes and correlations: blue (negative) - grey - red (positive);
# the group colours (teal, purple) are kept apart from both ends.
DIVERGING = LinearSegmentedColormap.from_list(
    "blue_grey_red", ["#184f95", "#6da7ec", "#f0efec", "#ef8a7a", "#b3261e"]
)

OUTCOME_LABELS = {
    "h1a": "H1a within-DN_A",
    "h1b": "H1b mPFC–PCC",
    "h2a": "H2a DMN–CON",
    "h2b": "H2b DMN–SN",
    "amygdala": "H3 amygdala",
    "dACC": "H3 dACC",
    "DLPFC": "H3 DLPFC",
    "mPFC": "H3 mPFC",
    "PCC": "H3 PCC",
    "h4a": "H4a caudate–SMN_B",
    "h4b": "H4b putamen–SMN_B",
    "h4c": "H4c thalamus–SMN_B",
}
CONFIRMATORY_FOLDERS = {
    "h1": "h1_within_dmn",
    "h2": "h2_dmn_between",
    "h3": "h3_seed_emotional",
    "h4": "h4_subcortical",
}
SENSITIVITY_FILES = ("overlap", "twotailed", "collapse")
BEHAVIOUR_LABELS = {
    "lifetime_psychedelics": "Lifetime psychedelic use",
    "lastyear_psychedelics": "Psychedelic use, last year",
    "piq_amp": "PIQ AMP",
    "piq_gap": "PIQ GAP",
    "meditation_hours": "Meditation hours",
}


def repo_root() -> Path:
    """Repository root (the folder holding ``config/``)."""
    path = Path(__file__).resolve()
    for parent in path.parents:
        if (parent / "config").is_dir() and (parent / "src").is_dir():
            return parent
    raise FileNotFoundError("repository root not found above " + str(path))


def output_dir(config: dict | None = None) -> Path:
    """Absolute ``paths.outputs`` of the active config."""
    config = config or load_config()
    path = Path(config["paths"]["outputs"])
    return path if path.is_absolute() else repo_root() / path


def set_style() -> None:
    """Matplotlib defaults shared by every figure: small type, recessive axes."""
    # fontTools warns about the macOS Helvetica tables when embedding it in PDF
    logging.getLogger("fontTools").setLevel(logging.ERROR)
    plt.rcParams.update(
        {
            "figure.dpi": 110,
            "font.family": "sans-serif",
            "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
            "pdf.fonttype": 42,  # embed TrueType fonts so PDFs look the same everywhere
            "mathtext.fontset": "custom",  # subscripts etc. in the same typeface
            "mathtext.rm": "Helvetica",
            "mathtext.it": "Helvetica:italic",
            "mathtext.bf": "Helvetica:bold",
            "mathtext.cal": "Helvetica",  # no lookup of a cursive face
            "mathtext.sf": "Helvetica",
            "ps.fonttype": 42,
            "savefig.dpi": 300,
            "font.size": 9,
            "axes.titlesize": 9,
            "axes.labelsize": 9,
            "axes.edgecolor": INK_SECONDARY,
            "axes.labelcolor": INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "xtick.color": INK_SECONDARY,
            "ytick.color": INK_SECONDARY,
            "legend.frameon": False,
            "svg.fonttype": "none",
            "svg.hashsalt": "psychedelics-rs-fc",  # stable SVG ids across runs
        }
    )


# No creation date in the files, so re-running a notebook changes nothing.
NO_DATE = {"svg": {"Date": None}, "png": {"Date": None}, "pdf": {"CreationDate": None}}


def save_figure(fig: Figure, name: str) -> list[Path]:
    """Write ``reports/figures/<name>`` as SVG, PNG and PDF; return the paths."""
    out_dir = repo_root() / "reports" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [out_dir / f"{name}.{ext}" for ext in NO_DATE]
    for path in paths:
        fig.savefig(path, bbox_inches="tight", metadata=NO_DATE[path.suffix[1:]])
    return paths


def save_table(table: pd.DataFrame, name: str) -> Path:
    """Write ``reports/tables/<name>.tsv``; return its path."""
    out_dir = repo_root() / "reports" / "tables"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.tsv"
    table.to_csv(path, sep="\t", index=False)
    return path


def read_family_stats(
    folder: Path, exclude: tuple[str, ...] = SENSITIVITY_FILES
) -> pd.DataFrame:
    """All ``group_*_stats.tsv`` of one results folder, one row per outcome.

    Files whose name contains any of ``exclude`` (sensitivity families) are
    skipped. Raises ``FileNotFoundError`` if nothing is found.
    """
    files = sorted(
        f
        for f in folder.glob("group_*_stats.tsv")
        if not any(e in f.name for e in exclude)
    )
    if not files:
        raise FileNotFoundError(f"no stats tables in {folder}")
    return pd.concat([pd.read_csv(f, sep="\t", index_col=0) for f in files])


def confirmatory_stats(outputs: Path, subfolder: str = "") -> pd.DataFrame:
    """Primary-family stats of H1-H4 from one outputs folder, in hypothesis order.

    Parameters
    ----------
    outputs : Path
        An outputs folder (primary or a sensitivity variant).
    subfolder : str, optional
        E.g. ``"robustness/schaefer400-17networks"`` (H3-H4 only).
    """
    frames = []
    for folder in CONFIRMATORY_FOLDERS.values():
        path = outputs / "confirmatory" / folder / subfolder
        if path.is_dir() and any(path.glob("group_*_stats.tsv")):
            frames.append(read_family_stats(path))
    stats = pd.concat(frames)
    return stats.loc[[o for o in OUTCOME_LABELS if o in stats.index]]


def results_table(
    stats: pd.DataFrame, labels: dict[str, str] | None = None
) -> pd.DataFrame:
    """Manuscript-style table: means, d [95% CI], p, p FDR, permutation p, BF01, TOST.

    BF01 is reported at the default prior width r = 0.7071.
    """
    labels = labels or OUTCOME_LABELS

    def fmt_p(p: float) -> str:
        return "< .001" if p < 0.001 else f"{p:.3f}"

    rows = []
    for outcome, row in stats.iterrows():
        rows.append(
            {
                "Test": labels.get(outcome, outcome),
                "Tail": "one" if row.get("alternative") == "greater" else "two",
                "Users M": f"{row['mean_users']:.3f}",
                "Non-users M": f"{row['mean_nonusers']:.3f}",
                "d [95% CI]": f"{row['cohens_d']:.2f} [{row['d_ci_low']:.2f}, {row['d_ci_high']:.2f}]",
                "ANCOVA p": fmt_p(row["ancova_p"]),
                "p FDR": fmt_p(row["ancova_p_fdr"]),
                "perm. p": fmt_p(row["perm_p"]),
                "BF01": f"{1 / row['bf10_r0.7071']:.2f}",
                "TOST p": fmt_p(row["tost_p"]),
            }
        )
    return pd.DataFrame(rows)


def significance_stars(p: float) -> str:
    """Asterisks for an FDR-corrected p: * < .05, ** < .01, *** < .001; else ''."""
    return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""


def group_boxplot(
    ax, data: pd.DataFrame, outcome: str, p_fdr: float | None = None, seed: int = 0
) -> None:
    """Box plot of one outcome by group with the participants drawn inside.

    Boxes are semi-transparent in the group colour: interquartile range,
    black median, whiskers to the most extreme values within 1.5 IQR.
    Participants are jittered points over the box. With ``p_fdr`` below .05
    a bracket with asterisks is drawn over the two groups.
    """
    rng = np.random.default_rng(seed)
    tops = []
    for x, group in enumerate(GROUP_ORDER):
        values = data.loc[data["group"] == group, outcome].dropna().to_numpy()
        color = GROUP_COLORS[group]
        box = ax.boxplot(
            values,
            positions=[x],
            widths=0.55,
            patch_artist=True,
            showfliers=False,
            medianprops={"color": INK, "lw": 1.6},
            whiskerprops={"color": INK, "lw": 0.9},
            capprops={"color": INK, "lw": 0.9},
            boxprops={"edgecolor": INK, "lw": 0.9},
        )
        box["boxes"][0].set_facecolor(color)
        box["boxes"][0].set_alpha(0.35)
        ax.scatter(
            x + rng.uniform(-0.17, 0.17, len(values)),
            values,
            s=11,
            color=color,
            alpha=0.85,
            linewidths=0.3,
            edgecolors="white",
            zorder=3,
        )
        tops.append(values.max())
    ax.set_xticks([0, 1], [GROUP_LABELS[g] for g in GROUP_ORDER])
    ax.set_xlim(-0.6, 1.6)
    low, high = data[outcome].min(), data[outcome].max()
    if low < 0 < high:
        ax.axhline(0, color=GRID, lw=0.8, zorder=0)
    stars = significance_stars(p_fdr) if p_fdr is not None else ""
    span = high - low
    if stars:
        y = max(tops) + 0.08 * span
        ax.plot(
            [0, 0, 1, 1], [y - 0.03 * span, y, y, y - 0.03 * span], color=INK, lw=0.9
        )
        ax.text(
            0.5,
            y - 0.06 * span,
            stars,
            ha="center",
            va="bottom",
            fontsize=13,
            color=INK,
        )
    ax.set_ylim(low - 0.05 * span, high + 0.22 * span)


def plot_group_values(
    data: pd.DataFrame,
    outcomes: list[str],
    labels: dict[str, str] | None = None,
    stats: pd.DataFrame | None = None,
    ylabel: str = "Mean Fisher-z FC",
    ncols: int | None = None,
) -> Figure:
    """One box plot per outcome (`group_boxplot`), scales not shared.

    Parameters
    ----------
    data : pd.DataFrame
        One row per subject with ``group`` and every outcome column.
    outcomes : list of str
        Columns to plot, one panel each.
    stats : pd.DataFrame, optional
        Stats indexed by outcome; adds Cohen's d to the title and asterisks
        for the FDR-corrected ANCOVA p.
    """
    labels = labels or OUTCOME_LABELS
    ncols = ncols or len(outcomes)
    nrows = int(np.ceil(len(outcomes) / ncols))
    fig, axes = plt.subplots(
        nrows, ncols, figsize=(2.0 * ncols, 2.8 * nrows), squeeze=False
    )
    for ax, outcome in zip(axes.flat, outcomes, strict=False):
        p_fdr, title = None, labels.get(outcome, outcome)
        if stats is not None and outcome in stats.index:
            row = stats.loc[outcome]
            p_fdr = row["ancova_p_fdr"]
            title += f"\nd = {row['cohens_d']:.2f}"
        group_boxplot(ax, data, outcome, p_fdr)
        ax.set_title(title, loc="left")
    for ax in axes.flat[len(outcomes) :]:
        ax.set_visible(False)
    for row_axes in axes:
        row_axes[0].set_ylabel(ylabel)
    fig.tight_layout()
    return fig


def plot_forest(
    table: pd.DataFrame,
    label: str = "label",
    variant: str | None = None,
    xlabel: str = "Cohen's d (users − non-users) with 95% CI",
) -> Figure:
    """Effect sizes with 95% CIs, one row per test (and per variant if given).

    ``table`` needs columns ``label``, ``cohens_d``, ``d_ci_low``,
    ``d_ci_high`` and ``ancova_p_fdr``; FDR-significant rows are filled,
    others open. With ``variant``, rows of the same label are grouped and
    variants are offset vertically, primary first; each variant has its own
    marker shape as well as its own grey, so identity never rests on shade
    alone. Dashed lines mark the SESOI (d = ±0.5).
    """
    labels = list(dict.fromkeys(table[label]))
    variants = list(dict.fromkeys(table[variant])) if variant else [None]
    height = 0.12 * len(labels) * len(variants) + 0.35 * len(labels) + 0.6
    fig, ax = plt.subplots(figsize=(6.2, height))
    shades = plt.cm.Greys(np.linspace(0.95, 0.5, len(variants)))
    markers = ["o", "s", "D", "^", "v", "P", "X", "*"]
    step = 0.8 / max(len(variants), 1)
    for v_idx, v in enumerate(variants):
        rows = table if v is None else table[table[variant] == v]
        for _, row in rows.iterrows():
            y = labels.index(row[label]) + (v_idx - (len(variants) - 1) / 2) * step
            significant = row["ancova_p_fdr"] < 0.05
            ax.plot(
                [row["d_ci_low"], row["d_ci_high"]], [y, y], color=shades[v_idx], lw=1.5
            )
            ax.plot(
                row["cohens_d"],
                y,
                markers[v_idx % len(markers)],
                color=shades[v_idx],
                markerfacecolor=shades[v_idx] if significant else "white",
                markersize=4.5,
            )
    if variant:
        for v_idx, v in enumerate(variants):
            ax.plot([], [], markers[v_idx % len(markers)], color=shades[v_idx], label=v)
        ax.plot([], [], "o", color=INK, label="filled: p FDR < .05")
        ax.plot(
            [], [], "o", color=INK, markerfacecolor="white", label="open: p FDR ≥ .05"
        )
        ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8)
    ax.axvline(0, color=INK_SECONDARY, lw=0.8)
    for bound in (-0.5, 0.5):
        ax.axvline(bound, color=GRID, lw=0.8, ls="--", zorder=0)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.set_xlabel(xlabel)
    fig.tight_layout()
    return fig


def plot_correlation_grid(
    family: pd.DataFrame, value: str = "rho", fdr: str = "p_fdr"
) -> Figure:
    """Heatmap of correlations (rows: FC inputs, columns: behaviour).

    Cells are annotated with rho; an asterisk marks FDR-corrected p < .05.
    """
    grid = family.pivot(index="fc", columns="behaviour", values=value)
    sig = family.pivot(index="fc", columns="behaviour", values=fdr)
    grid = grid.loc[family["fc"].unique(), family["behaviour"].unique()]
    sig = sig.loc[grid.index, grid.columns]
    fig, ax = plt.subplots(
        figsize=(1.2 * grid.shape[1] + 2.2, 0.45 * grid.shape[0] + 1.2)
    )
    image = ax.imshow(
        grid.to_numpy(), cmap=DIVERGING, vmin=-0.6, vmax=0.6, aspect="auto"
    )
    for i in range(grid.shape[0]):
        for j in range(grid.shape[1]):
            mark = "*" if sig.iat[i, j] < 0.05 else ""
            ax.text(
                j,
                i,
                f"{grid.iat[i, j]:.2f}{mark}",
                ha="center",
                va="center",
                fontsize=8,
                color=INK,
            )
    ax.set_xticks(
        range(grid.shape[1]),
        [BEHAVIOUR_LABELS.get(c, c) for c in grid.columns],
        rotation=30,
        ha="right",
    )
    ax.set_yticks(range(grid.shape[0]), [OUTCOME_LABELS.get(r, r) for r in grid.index])
    ax.spines[:].set_visible(False)
    fig.colorbar(image, ax=ax, label=f"Spearman {value.replace('_', ' ')}", shrink=0.8)
    fig.tight_layout()
    return fig


def load_cohort(config: dict | None = None, behaviour: bool = False) -> pd.DataFrame:
    """Analysis cohort of the active config (participants, mean FD, exclusions).

    With ``behaviour=True`` the questionnaire variables of
    ``subjects.behaviour_csv`` are merged in (``participants.load_behaviour``).
    """
    from psychedelics_rs_fc.participants import build_analysis_cohort, load_behaviour

    config = config or load_config()
    root = repo_root()
    cohort = build_analysis_cohort(
        pd.read_csv(root / config["subjects"]["file"], sep="\t"),
        pd.read_csv(output_dir(config) / "qc" / "motion_summary.tsv", sep="\t"),
        config["subjects"]["exclude"],
    )
    if behaviour:
        table = load_behaviour(pd.read_csv(config["subjects"]["behaviour_csv"]))
        cohort = cohort.merge(table, on="sub", how="left")
    return cohort


def plot_overview(stats: pd.DataFrame) -> Figure:
    """All confirmatory tests: Cohen's d with 95% CI, grouped by hypothesis.

    The equivalence region (SESOI, d = ±0.5) is shaded; filled markers pass
    FDR (p < .05 within the family); a dagger marks one-tailed tests. Columns
    on the right give d [95% CI], FDR-corrected p and BF01 (r = 0.707).

    Parameters
    ----------
    stats : pd.DataFrame
        Output of `confirmatory_stats` (index: outcomes in hypothesis order).
    """
    families = {
        "H1 · within-DMN": ["h1a", "h1b"],
        "H2 · DMN between-network": ["h2a", "h2b"],
        "H3 · emotional-processing seeds": ["amygdala", "dACC", "DLPFC", "mPFC", "PCC"],
        "H4 · subcortical–sensorimotor": ["h4a", "h4b", "h4c"],
    }
    short = {
        "h1a": "within-DN_A",
        "h1b": "mPFC–PCC",
        "h2a": "DMN–CON",
        "h2b": "DMN–SN",
        "h4a": "caudate–SMN_B",
        "h4b": "putamen–SMN_B",
        "h4c": "thalamus–SMN_B",
    }
    rows, y = [], 0.0
    for family, outcomes in families.items():
        rows.append(("header", family, y))
        y += 0.9
        for outcome in outcomes:
            if outcome in stats.index:
                rows.append(("test", outcome, y))
                y += 1.0
        y += 0.35
    fig, (ax_label, ax, ax_text) = plt.subplots(
        1,
        3,
        figsize=(7.2, 0.24 * y + 0.8),
        sharey=True,
        gridspec_kw={"width_ratios": [1.2, 2.6, 2.2], "wspace": 0.02},
    )
    ax.axvspan(-0.5, 0.5, color="#ecebe7", zorder=0, lw=0)
    ax.axvline(0, color=INK_SECONDARY, lw=0.8, zorder=1)
    for kind, item, ypos in rows:
        if kind == "header":
            # figure-level text is drawn after the axes, so it is never covered
            fig.text(
                0,
                ypos,
                item,
                fontsize=8.5,
                fontweight="bold",
                va="center",
                transform=blended_transform_factory(
                    ax_label.transAxes, ax_label.transData
                ),
            )
            continue
        row = stats.loc[item]
        significant = row["ancova_p_fdr"] < 0.05
        ax.plot(
            [row["d_ci_low"], row["d_ci_high"]],
            [ypos, ypos],
            color=INK,
            lw=1.4,
            zorder=2,
        )
        ax.plot(
            row["cohens_d"],
            ypos,
            "o",
            color=INK,
            markerfacecolor=INK if significant else "white",
            markersize=5.5,
            zorder=3,
        )
        dagger = "†" if row.get("alternative") == "greater" else ""
        ax_label.text(
            0.06, ypos, short.get(item, item) + dagger, fontsize=8, va="center"
        )
        columns = [
            f"{row['cohens_d']:.2f} [{row['d_ci_low']:.2f}, {row['d_ci_high']:.2f}]",
            f"{row['ancova_p_fdr']:.3f}",
            f"{1 / row['bf10_r0.7071']:.2f}",
        ]
        for x, text in zip((0.6, 0.82, 1.0), columns, strict=True):
            ax_text.text(x, ypos, text, fontsize=8, va="center", ha="right")
    for x, text in zip(
        (0.6, 0.82, 1.0), ("d [95% CI]", "p FDR", r"BF$_{01}$"), strict=True
    ):
        ax_text.text(
            x, -0.9, text, fontsize=8, va="center", ha="right", color=INK_SECONDARY
        )
    for side in (ax_label, ax_text):
        side.set_xlim(0, 1)
        side.axis("off")
    ax.set_xlim(-1.0, 1.3)
    ax.set_ylim(y, -1.5)
    ax.set_xticks([-1, -0.5, 0, 0.5, 1])
    ax.spines[["left"]].set_visible(False)
    ax.tick_params(axis="y", left=False, labelleft=False)
    ax.set_xlabel("Cohen's d, users − non-users (95% CI)")
    ax.set_facecolor("none")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.97, bottom=0.12)
    return fig


H3_SEEDS = ["amygdala", "dACC", "DLPFC", "mPFC", "PCC"]
H3_TARGET_LABELS = {
    "ACC": "ACC",
    "FMC": "Frontal\nmedial",
    "frontalpole": "Frontal\npole",
    "MFG": "MFG",
    "amygdala": "Amygdala",
    "parahippocampal": "Parahippo-\ncampal",
    "fusiform": "Fusiform",
}


def cohens_d(users: pd.Series, nonusers: pd.Series) -> float:
    """Unadjusted Cohen's d (users − non-users), pooled standard deviation."""
    n_u, n_n = len(users), len(nonusers)
    pooled = np.sqrt(
        ((n_u - 1) * users.var() + (n_n - 1) * nonusers.var()) / (n_u + n_n - 2)
    )
    return float((users.mean() - nonusers.mean()) / pooled)


def h3_target_effects(outputs: Path, cohort: pd.DataFrame) -> pd.DataFrame:
    """Descriptive Cohen's d per H3 seed (rows) and target (columns).

    Reads each subject's seed FC to the Harvard-Oxford targets with seed voxels
    removed (``target_set == "harvardoxford-exclusive"``, decision 010); the
    amygdala seed has no amygdala target, so that cell is NaN.
    """
    from psychedelics_rs_fc.io import make_filename

    frames = []
    for seed in H3_SEEDS:
        for sub in cohort["sub"]:
            table = pd.read_csv(
                outputs
                / "seed_fc"
                / make_filename(
                    sub=sub,
                    seed=seed,
                    atlas="schaefer200-17networks",
                    metric="pearson",
                    suffix="seedfc",
                ),
                sep="\t",
            )
            table = table[table["target_set"] == "harvardoxford-exclusive"]
            frames.append(table.assign(sub=sub, seed=seed))
    long = pd.concat(frames).merge(cohort[["sub", "group"]], on="sub")
    effects = (
        long.groupby(["seed", "target"])
        .apply(
            lambda g: cohens_d(
                g.loc[g["group"] == "users", "z"], g.loc[g["group"] == "nonusers", "z"]
            ),
            include_groups=False,
        )
        .unstack()
    )
    return effects.reindex(index=H3_SEEDS, columns=list(H3_TARGET_LABELS))


def plot_h3_figure(
    values: pd.DataFrame,
    stats: pd.DataFrame,
    brain_images: dict[str, list[np.ndarray]],
) -> Figure:
    """Figure 3: H3 seed connectivity by group and effect sizes per target.

    (a) For each seed, the H3 outcome (mean FC with the seven target regions)
    as a box plot per group, with Cohen's d in the title and asterisks for the
    FDR-corrected p. (b) Under each seed, its targets on the brain coloured by
    descriptive Cohen's d (``schematic.h3_effect_images``: lateral and medial
    surface, coronal slice through the amygdala), seed in dark grey.
    """
    from matplotlib.cm import ScalarMappable
    from matplotlib.colors import Normalize
    from matplotlib.patches import Patch

    from psychedelics_rs_fc.schematic import SEED_FILL

    # layout in inches, bottom-up: colour bar, brain columns, then panel a
    width, left, right = 7.2, 0.08, 0.99
    brain_w, brain_gap, slice_h = 1.12, 0.04, 0.62
    surface_h = max(
        brain_w * img.shape[0] / img.shape[1]
        for images in brain_images.values()
        for img in images[:2]
    )
    bar_h, label_h, title_h = 0.62, 0.2, 0.34
    brains_h = 2 * surface_h + slice_h + 2 * brain_gap
    b_top = bar_h + brains_h + label_h + title_h
    a_h, a_bottom_pad, a_top_pad = 1.43, 0.42, 0.62
    height = b_top + a_bottom_pad + a_h + a_top_pad
    fig = plt.figure(figsize=(width, height))

    a_bottom = (b_top + a_bottom_pad) / height
    top = fig.add_gridspec(
        1,
        len(H3_SEEDS),
        left=left,
        right=right,
        top=a_bottom + a_h / height,
        bottom=a_bottom,
        wspace=0.45,
    )
    centers = []
    for k, seed in enumerate(H3_SEEDS):
        ax = fig.add_subplot(top[0, k])
        row = stats.loc[seed]
        group_boxplot(ax, values, seed, row["ancova_p_fdr"])
        ax.set_xticks([0, 1], ["Non-\nusers", "Users"])
        ax.set_title(f"{seed}\nd = {row['cohens_d']:.2f}", fontsize=8)
        ax.tick_params(labelsize=7)
        if k == 0:
            ax.set_ylabel("Mean FC with targets (Fisher z)", fontsize=8)
        position = ax.get_position()
        centers.append((position.x0 + position.x1) / 2 * width)

    for seed, x_center in zip(H3_SEEDS, centers, strict=True):
        y = b_top - title_h
        fig.text(x_center / width, y / height, seed, fontsize=8, ha="center", va="top")
        y -= label_h
        for index, img in enumerate(brain_images[seed]):
            if index < 2:
                h = surface_h
                w = h * img.shape[1] / img.shape[0]
            else:
                h = slice_h
                w = h * img.shape[1] / img.shape[0]
            y -= h
            ax = fig.add_axes(
                [(x_center - w / 2) / width, y / height, w / width, h / height]
            )
            ax.imshow(img, interpolation="lanczos")
            ax.axis("off")
            y -= brain_gap

    bar_w = 2.2
    cax = fig.add_axes(
        [(width - bar_w) / 2 / width, 0.36 / height, bar_w / width, 0.09 / height]
    )
    colorbar = fig.colorbar(
        ScalarMappable(norm=Normalize(-0.8, 0.8), cmap=DIVERGING),
        cax=cax,
        orientation="horizontal",
    )
    colorbar.set_ticks([-0.8, -0.4, 0, 0.4, 0.8])
    colorbar.ax.tick_params(labelsize=7)
    colorbar.set_label("Cohen's d, users − non-users", fontsize=8)
    fig.legend(
        handles=[Patch(facecolor=SEED_FILL, edgecolor="none", label="seed")],
        loc="center left",
        bbox_to_anchor=(((width + bar_w) / 2 + 0.25) / width, 0.405 / height),
        fontsize=7.5,
        frameon=False,
        handlelength=1.0,
        handletextpad=0.4,
    )

    a_title = (height - 0.08) / height
    fig.text(0.01, a_title, "a", fontsize=10, fontweight="bold", va="top")
    fig.text(
        0.04,
        a_title,
        "Seed connectivity with the target regions (mean of the seven targets)",
        fontsize=9,
        va="top",
    )
    b_title = (b_top - 0.04) / height
    fig.text(0.01, b_title, "b", fontsize=10, fontweight="bold", va="top")
    fig.text(
        0.04,
        b_title,
        "Group difference for each target region (descriptive)",
        fontsize=9,
        va="top",
    )
    return fig
