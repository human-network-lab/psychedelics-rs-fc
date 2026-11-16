# Code style — psychedelics-rs-fc

How to format code and functions in this repo. This is the source of
truth; `CLAUDE.md` and `CONTRIBUTING.md` point here.

Naming of files, subjects, atlases, and derivatives lives separately in
[`naming.md`](naming.md) — this document covers *code* formatting only.

---

## 1. Formatter and linter

`ruff` is the single tool for both linting and formatting (it replaces
black + isort + flake8). Do not hand-format — let ruff do it.

```bash
ruff format src/ scripts/ tests/     # apply formatting
ruff check src/ scripts/ tests/      # lint (must pass before a PR)
ruff check --fix src/                # auto-fix what it can
```

- **Line length:** 88 characters (ruff default).
- **Indentation:** 4 spaces, never tabs.
- **Quotes:** double quotes (ruff default).
- **Imports:** ordered by ruff — stdlib, third-party, then local
  (`psychedelics_rs_fc`), each group separated by a blank line. Never
  use `from module import *`.

Run `ruff format` before every commit; CI (`.github/workflows/ci.yml`) checks
formatting and lint on every push.

---

## 2. Naming inside code

File naming lives in `naming.md`; the conventions inside code are:

| Element | Convention | Example |
|---|---|---|
| Functions | `snake_case`, verb-first | `compute_fc_matrix()` |
| Variables | `snake_case` | `fd_threshold` |
| Constants | `UPPER_SNAKE` | `N_PARCELS = 200` |
| Classes | `PascalCase` | `SeedTimeseries` |
| Modules | `snake_case.py` | `parcellation.py` |
| Private helpers | leading underscore | `_load_confounds()` |

Names should say *what*, not *how*: `regress_confounds` not `do_step3`.
Avoid abbreviations except established domain ones (`fc`, `fd`, `roi`,
`tr`, `gsr`, `fdr`).

---

## 3. Anatomy of a function

Every reusable function in `src/` follows this shape:

```python
def compute_fc_matrix(
    timeseries: np.ndarray,
    method: str = "pearson",
) -> np.ndarray:
    """Compute a functional connectivity matrix from parcel timeseries.

    Parameters
    ----------
    timeseries : np.ndarray
        Array of shape (n_timepoints, n_parcels) with one column per
        parcel.
    method : str, optional
        Connectivity metric. Currently only ``"pearson"`` is supported
        (default).

    Returns
    -------
    np.ndarray
        Symmetric (n_parcels, n_parcels) connectivity matrix with ones
        on the diagonal.

    Raises
    ------
    ValueError
        If ``method`` is not a supported metric.
    """
    if method != "pearson":
        raise ValueError(f"Unsupported FC method: {method!r}")
    ...
```

Rules:

- **Type hints on every signature** — arguments and return. Use
  `np.ndarray`, `pd.DataFrame`, `Path`, etc. Use `| None` for optional
  values (e.g. `seed: str | None = None`), not `Optional[...]`.
- **NumPy-style docstring on every public function** (the style above).
  Sections: one-line summary, `Parameters`, `Returns`, and `Raises`
  when the function raises. No build step — docstrings are read in
  source.
- **Private helpers** (leading underscore) may use a one-line docstring.
- **Keep functions short and single-purpose.** If a function does
  "compute X *and* save it", split it.
- **Fail loudly.** Validate inputs and `raise ValueError` /
  `FileNotFoundError` with a clear message rather than returning silently.

---

## 4. Paths and filenames

These are hard rules in this repo, not style preferences:

- **No hardcoded paths.** Every path comes from `config/config.yaml`
  via `src/psychedelics_rs_fc/config.py`. A hardcoded absolute path is
  a bug.
- **No f-string filename construction in scripts.** Build every
  derivative filename with `make_filename` from
  `src/psychedelics_rs_fc/io.py`, so the BIDS-like grammar in
  `naming.md` stays in one place.
- **Read and write tables through `io.py`.** `read_fc`, `read_timeseries`,
  `read_seed_fc` and `read_values` read the per-subject derivatives,
  `write_table` writes a group-level table (name from `make_filename`, one
  "wrote" line); a script carries no `read_csv` of a derivative and no
  `to_csv` of a group table of its own.
- Use `pathlib.Path`, not `os.path` or string concatenation, for path
  manipulation.

```python
# wrong
out = f"outputs/fc/sub-{n}_atlas-{atlas}_fc.tsv"

# right
from psychedelics_rs_fc.io import make_filename
out = make_filename(sub=n, atlas=atlas, metric="pearson", suffix="fc", ext="tsv")
```

---

## 5. Scripts vs. library vs. notebooks

- **`src/`** — reusable, tested functions. Every new function gets a
  matching test in `tests/`. Full docstrings + type hints.
- **`scripts/`** — numbered, standalone, CLI-runnable pipeline steps.
  They orchestrate `src/` functions; they should contain little logic
  of their own. Read inputs from disk, write outputs to disk. What every
  analysis script shares lives in the library, once: the cohort
  (`participants.load_cohort`), the registered covariates, families and
  tails (`registered.py`), the statistics settings of the config
  (`config.stats_settings`, unpacked into `compare_*`). Scripts import the
  installed package (`pip install -e .`); there is no `sys.path` juggling.
- **`notebooks/`** — `00–11` present the results as in the manuscript: they
  read `outputs/`, compute no statistic, and write figures and tables with
  `src/psychedelics_rs_fc/report.py`. Exploration goes in
  `notebooks/exploration/`; anything reusable is lifted into `src/` (with a
  test) before a PR.

Top of every script: a module docstring stating what the step does, its
inputs, and its outputs.

---

## 6. Libraries first

Prefer established, maintained libraries over reimplementing: `nilearn`
(FC, parcellation), `pingouin` / `statsmodels` / `scipy` (statistics),
`bctpy` (graph metrics), `pandas` (tabular data). Only write from
scratch when no maintained option exists — and note why in the
docstring.

---

## 7. Reproducibility touches that affect code

- Pin the random seed from `config.yaml` (`statistics.random_seed`)
  wherever randomness enters — never a bare `np.random` call without it.
- Don't mutate inputs in place unless the function name says so
  (`_inplace` suffix); return new arrays/frames.
- The scripts in `scripts/40_confirmatory/` (40–46) are locked to
  the preregistration — do not change their statistical logic without a
  PI decision logged in `docs/decisions/`.
