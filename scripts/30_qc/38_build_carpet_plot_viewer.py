"""
Build a local HTML viewer for all subjects' denoising carpet plots.

Sidebar lists every subject with a carpet plot from
35_plot_denoising_diagnostics.py; clicking one displays its plot. Subjects
flagged for high peak motion (docs/decisions/008) are badged.

By default, images are referenced by relative path (fast, lightweight, for
local use). With --embed, images are base64-embedded into a single
standalone HTML file (larger, but one file — no accompanying folder of PNGs
needed — for sending to a collaborator).

Depends on 35_plot_denoising_diagnostics.py and 30_motion_summary.py having
already run.

Usage
-----
    python 38_build_carpet_plot_viewer.py           # local, referenced images
    python 38_build_carpet_plot_viewer.py --embed    # standalone, for sharing
"""

import argparse
import base64
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from psychedelics_rs_fc.config import load_config

PLOT_SUFFIX = "_task-rest_desc-denoising_qc.png"


def run(config: dict, embed: bool) -> None:
    outputs_dir = Path(config["paths"]["outputs"])
    qc_plots_dir = outputs_dir / "qc_plots"
    motion_summary_path = outputs_dir / "qc" / "motion_summary.tsv"

    plot_paths = sorted(qc_plots_dir.glob(f"sub-*{PLOT_SUFFIX}"))
    if not plot_paths:
        sys.exit(
            f"no carpet plots found in {qc_plots_dir} — run 35_plot_denoising_diagnostics.py first"
        )

    motion = (
        pd.read_csv(motion_summary_path, sep="\t", index_col="sub")
        if motion_summary_path.exists()
        else None
    )

    rows = []
    for plot_path in plot_paths:
        padded_sub = plot_path.name.removesuffix(PLOT_SUFFIX)  # e.g. "sub-001"
        n = int(re.search(r"\d+", padded_sub).group())
        short_sub = (
            f"sub-{n:02d}"  # matches motion_summary.tsv / fMRIPrep folder naming
        )

        meta = ""
        flagged = False
        if motion is not None and short_sub in motion.index:
            m = motion.loc[short_sub]
            flagged = bool(m["high_peak_motion"])
            meta = (
                f"mean FD {m['mean_fd']:.3f}mm &middot; {m['pct_flagged']:.1%} flagged"
            )

        if embed:
            encoded = base64.b64encode(plot_path.read_bytes()).decode("ascii")
            src = f"data:image/png;base64,{encoded}"
        else:
            src = plot_path.name

        rows.append(
            {
                "id": padded_sub,
                "file": src,
                "meta": meta,
                "flagged": flagged,
            }
        )

    sidebar_items = "\n".join(
        f'''      <li>
        <button class="sub-btn{" flagged" if r["flagged"] else ""}" data-file="{r["file"]}" data-sub="{r["id"]}">
          <span class="sub-id">{r["id"]}</span>{' <span class="badge">high motion</span>' if r["flagged"] else ""}
          <span class="sub-meta">{r["meta"]}</span>
        </button>
      </li>'''
        for r in rows
    )

    first_file = rows[0]["file"]
    first_id = rows[0]["id"]

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Carpet plots — {len(rows)} subjects</title>
<style>
  :root {{ color-scheme: light dark; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; display: flex; height: 100vh; font-family: -apple-system, sans-serif;
  }}
  nav {{
    width: 260px; overflow-y: auto; border-right: 1px solid #8884;
    padding: 8px; flex-shrink: 0;
  }}
  nav h1 {{ font-size: 14px; margin: 4px 8px 12px; opacity: 0.7; }}
  ul {{ list-style: none; margin: 0; padding: 0; }}
  .sub-btn {{
    width: 100%; text-align: left; padding: 8px 10px; margin-bottom: 2px;
    border: none; border-radius: 6px; background: none; cursor: pointer;
    display: flex; flex-direction: column; gap: 2px; font-size: 13px;
    color: inherit;
  }}
  .sub-btn:hover {{ background: #8882; }}
  .sub-btn.active {{ background: #4a90e222; outline: 1px solid #4a90e2; }}
  .sub-btn.flagged .sub-id {{ color: #d9534f; }}
  .sub-id {{ font-weight: 600; }}
  .sub-meta {{ font-size: 11px; opacity: 0.65; }}
  .badge {{
    font-size: 10px; background: #d9534f; color: white; padding: 1px 6px;
    border-radius: 8px; margin-left: 6px;
  }}
  main {{ flex: 1; display: flex; flex-direction: column; align-items: center; padding: 16px; overflow: auto; }}
  main h2 {{ margin: 0 0 12px; font-size: 16px; }}
  main img {{ max-width: 100%; border: 1px solid #8884; border-radius: 4px; }}
</style>
</head>
<body>
  <nav>
    <h1>{len(rows)} subjects</h1>
    <ul>
{sidebar_items}
    </ul>
  </nav>
  <main>
    <h2 id="current-sub">{first_id}</h2>
    <img id="plot" src="{first_file}" alt="carpet plot">
  </main>
<script>
  document.querySelectorAll('.sub-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('.sub-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById('plot').src = btn.dataset.file;
      document.getElementById('current-sub').textContent = btn.dataset.sub;
    }});
  }});
  document.querySelector('.sub-btn').classList.add('active');
</script>
</body>
</html>
"""

    out_name = (
        "carpet_plot_viewer_standalone.html" if embed else "carpet_plot_viewer.html"
    )
    out_path = qc_plots_dir / out_name
    out_path.write_text(html)
    size_mb = out_path.stat().st_size / 1_000_000
    print(f"wrote {out_path} ({len(rows)} subjects, {size_mb:.0f}MB)")
    print(f"open with: open {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--embed",
        action="store_true",
        help="embed images inline for a single shareable file",
    )
    args = parser.parse_args()

    run(load_config(), embed=args.embed)


if __name__ == "__main__":
    main()
