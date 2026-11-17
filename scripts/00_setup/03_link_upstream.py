"""
Link a sensitivity variant to the denoising and FC of a run with the same FD threshold.

Denoising, parcel and seed timeseries and FC depend only on the FD threshold
(docs/decisions/011). A variant whose config sets ``paths.upstream`` (e.g.
config/variants/n67.yaml -> outputs_fd05/) reuses those folders through
relative symlinks and recomputes only QC (30-32) and the hypothesis tests
(40-43). ``paths.upstream_folders`` narrows the links (e.g. the atlas-space
variant links only the denoising and recomputes the FC, docs/decisions/019).
A config without ``paths.upstream`` is left alone.

Usage
-----
    PSYCHEDELICS_RS_FC_CONFIG=config/variants/n67.yaml python 03_link_upstream.py
"""

from pathlib import Path

from psychedelics_rs_fc.config import load_config
from psychedelics_rs_fc.io import UPSTREAM_FOLDERS, link_upstream


def run(config: dict) -> None:
    upstream = config["paths"].get("upstream")
    if not upstream:
        print("paths.upstream not set — nothing to link")
        return
    outputs_dir = Path(config["paths"]["outputs"])
    folders = tuple(config["paths"].get("upstream_folders", UPSTREAM_FOLDERS))
    for link in link_upstream(outputs_dir, Path(upstream), folders):
        print(f"{link} -> {link.readlink()}")


def main() -> None:
    run(load_config())


if __name__ == "__main__":
    main()
