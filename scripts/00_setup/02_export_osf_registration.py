"""
Export the registered preregistration (OSF 28mjc) verbatim to Markdown.

The registered form is the authoritative preregistration; this script writes
every question of the OSF Preregistration template with the registered answer,
unchanged, so the repository mirrors exactly what is on OSF. Re-run it to check
that the mirror is current (the output is deterministic for a given registration).

Inputs:
    OSF API v2 (public): registrations/28mjc, its schema blocks and schema responses

Outputs:
    preregistration/osf_28mjc_registered.md

Usage
-----
    python 02_export_osf_registration.py
    python 02_export_osf_registration.py --registration 28mjc

See: docs/decisions/005, 011 (points where the registered text decides)
"""

import argparse
import html
import json
import sys
from pathlib import Path
from urllib.request import urlopen

API = "https://api.osf.io/v2"
OUTPUT = (
    Path(__file__).resolve().parents[2] / "preregistration" / "osf_28mjc_registered.md"
)


def get(url: str) -> dict:
    with urlopen(url, timeout=60) as response:
        return json.load(response)


def export(registration_id: str) -> str:
    registration = get(f"{API}/registrations/{registration_id}/")["data"]
    attributes = registration["attributes"]
    schema_url = registration["relationships"]["registration_schema"]["links"][
        "related"
    ]["href"]
    blocks = get(f"{schema_url}schema_blocks/?page%5Bsize%5D=200")["data"]
    responses = get(f"{API}/registrations/{registration_id}/schema_responses/")["data"]
    approved = [r for r in responses if r["attributes"]["reviews_state"] == "approved"]
    answers = approved[-1]["attributes"]["revision_responses"]

    lines = [
        f"# {attributes['title']}",
        "",
        (
            f"Registered on OSF: https://osf.io/{registration_id} "
            f"({attributes['registration_supplement']}, registered "
            f"{attributes['date_registered'][:10]}; {len(approved)} approved version(s))."
        ),
        "",
        (
            "Verbatim export of the registered responses by "
            "`scripts/00_setup/02_export_osf_registration.py`. This file, not "
            "`preregistration_amendment.md`, is the preregistration."
        ),
        "",
    ]
    label = None
    for block in blocks:
        block_attributes = block["attributes"]
        kind = block_attributes["block_type"]
        if kind == "page-heading":
            lines += [f"## {block_attributes['display_text']}", ""]
        elif kind == "section-heading":
            lines += [f"### {block_attributes['display_text']}", ""]
        elif kind == "question-label":
            label = block_attributes["display_text"].strip()
        elif key := block_attributes.get("registration_response_key"):
            answer = answers.get(key)
            if isinstance(answer, list):
                answer = "; ".join(
                    item if isinstance(item, str) else json.dumps(item)
                    for item in answer
                )
            answer = html.unescape(answer or "").strip() or "_(no response)_"
            lines += [f"**{label or key}**", "", answer, ""]
            label = None
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--registration", default="28mjc")
    args = parser.parse_args()
    text = export(args.registration)
    OUTPUT.write_text(text + "\n")
    print(f"wrote {OUTPUT} ({len(text.split())} words)")


if __name__ == "__main__":
    sys.exit(main())
