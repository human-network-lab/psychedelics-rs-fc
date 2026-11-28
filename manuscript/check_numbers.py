"""Check that the text of the article and the SI quotes no hand-typed result.

Usage: python3 check_numbers.py  (`make check-numbers`; also run in CI)

Every decimal number in Results, Discussion, Methods and the SI text
(supplement/*.tex; the table bodies are generated) must be a macro of numbers.tex
(make_numbers.py) or one of the design constants below: thresholds, priors,
acquisition parameters and software versions, which the analysis sets rather
than finds. Each macro of numbers.tex must also be used, so the file holds no
stale value. Integers are not checked (counts of parcels, permutations,
volumes). Exits with 1 and lists the numbers when either check fails.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
FILES = [HERE / "sections" / f"{name}.tex" for name in ("results", "discussion", "methods")]
FILES += sorted((HERE / "supplement").glob("*.tex"))

CONSTANTS = {
    "0.05",  # alpha
    "0.15", "0.2", "0.3", "0.5",  # FD thresholds (mm); 0.5 also the smallest effect of interest
    "0.7",  # effect size of the power analysis; pingouin version
    "0.707", "1.0",  # Cauchy prior widths (0.3 and 0.5 above)
    "3.5",  # influential-observation criterion
    "1.5",  # box-plot whiskers, times the IQR
    "0.008", "0.1",  # band-pass (Hz)
    "0.9", "2.32",  # T1w voxel size (mm), echo time (ms)
    "3.11", "1.17", "0.15",  # Python, SciPy, statsmodels versions
    "2.5",  # ANTs version in the fMRIPrep 24.0.1 container
}
DECIMAL = re.compile(r"(?<![\w.])\d+\.\d+(?![\w.])")
LAYOUT = re.compile(r"\d*\.\d+\\(?:textwidth|columnwidth|linewidth|textheight)|\\arraystretch\}\{\d*\.\d+\}")
COMMENT = re.compile(r"(?<!\\)%.*")
MACRO_USE = re.compile(r"\\([A-Za-z]+)")


def hand_typed(text: str) -> list[tuple[int, str]]:
    """Decimal numbers outside comments and layout lengths that are not constants."""
    found = []
    for i, line in enumerate(text.splitlines(), 1):
        line = LAYOUT.sub("", COMMENT.sub("", line))
        found += [(i, m.group()) for m in DECIMAL.finditer(line) if m.group() not in CONSTANTS]
    return found


def main() -> None:
    problems = []
    used = set()
    for path in FILES:
        text = path.read_text()
        problems += [f"{path.relative_to(HERE)}:{i}: {number}" for i, number in hand_typed(text)]
        used |= set(MACRO_USE.findall(COMMENT.sub("", text)))
    defined = re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", (HERE / "numbers.tex").read_text())
    problems += [f"numbers.tex: \\{name} is not used in the text" for name in defined if name not in used]
    if problems:
        print("Numbers to take from numbers.tex (make_numbers.py):\n" + "\n".join(problems))
        sys.exit(1)
    print(f"check_numbers: {len(defined)} values from numbers.tex, no hand-typed result")


if __name__ == "__main__":
    main()
