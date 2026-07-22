import numpy as np
import pandas as pd

from psychedelics_rs_fc.participants import clean_participants


def _raw_row(**kwargs):
    base = {"Sub_id": np.nan, "Group": np.nan, "Gender": np.nan, "Age": np.nan}
    base.update(kwargs)
    return base


def test_clean_participants_drops_non_participant_rows_and_maps_values():
    raw = pd.DataFrame(
        [
            _raw_row(),  # empty time slot
            _raw_row(Sub_id="Nie przyszedł"),  # no-show, never assigned a group
            _raw_row(Sub_id="01", Group="Non-users", Gender="Female", Age=47),
            _raw_row(
                Sub_id="54",
                Group="Users (nie wchodzi do analizy)",
                Gender="Female (nie wchodzi do analizy)",
                Age="24(nie)",
            ),  # flagged exclusion, dirty Group value
            _raw_row(Sub_id="64 (przerwane)", Age=24),  # discontinued mid-scan, Group left blank
            _raw_row(Sub_id=67, Group="Non-users", Gender="Male", Age=24),  # int Sub_id, not str
            _raw_row(Sub_id="03", Group="Users", Gender="Male", Age=33),
        ]
    )

    clean = clean_participants(raw)

    assert list(clean["sub"]) == ["sub-01", "sub-67", "sub-03"]
    assert list(clean["group"]) == ["nonusers", "nonusers", "users"]
    assert list(clean["sex"]) == ["F", "M", "M"]
    assert list(clean["age"]) == [47, 24, 33]


def test_clean_participants_empty_input_returns_empty_frame():
    raw = pd.DataFrame([_raw_row(), _raw_row(Sub_id="Nie przyszedł")])

    clean = clean_participants(raw)

    assert clean.empty
    assert list(clean.columns) == ["sub", "group", "age", "sex"]