import numpy as np
import pandas as pd
import pytest

from psychedelics_rs_fc.participants import (
    build_analysis_cohort,
    clean_participants,
    load_behaviour,
    load_matching,
    load_cohort,
    load_cohort_values,
    sample_characteristics,
)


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
            _raw_row(
                Sub_id="64 (przerwane)", Age=24
            ),  # discontinued mid-scan, Group left blank
            _raw_row(
                Sub_id=67, Group="Non-users", Gender="Male", Age=24
            ),  # int Sub_id, not str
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


def _participants():
    return pd.DataFrame(
        {
            "sub": ["sub-01", "sub-02", "sub-03", "sub-04"],
            "group": ["users", "nonusers", "users", "nonusers"],
            "age": [30, 31, 28, 40],
            "sex": ["F", "M", "M", "F"],
        }
    )


def _motion():
    return pd.DataFrame(
        {
            "sub": ["sub-04", "sub-03", "sub-02", "sub-01"],
            "mean_fd": [0.1, 0.2, 0.3, 0.4],
        }
    )


def test_build_analysis_cohort_drops_excluded_and_attaches_mean_fd():
    cohort = build_analysis_cohort(_participants(), _motion(), exclude=["sub-02"])

    assert cohort["sub"].tolist() == ["sub-01", "sub-03", "sub-04"]
    assert cohort["mean_fd"].tolist() == [0.4, 0.2, 0.1]


def test_build_analysis_cohort_drops_subjects_over_flagged_threshold():
    motion = _motion().assign(excluded=[False, True, False, False])  # sub-03 > 30 %

    cohort = build_analysis_cohort(_participants(), motion, exclude=["sub-02"])

    assert cohort["sub"].tolist() == ["sub-01", "sub-04"]
    assert list(cohort.columns) == ["sub", "group", "age", "sex", "mean_fd"]


def test_build_analysis_cohort_rejects_unknown_exclusion():
    with pytest.raises(ValueError, match="unknown subjects"):
        build_analysis_cohort(_participants(), _motion(), exclude=["sub-99"])


def test_build_analysis_cohort_rejects_missing_mean_fd():
    motion = _motion()[_motion()["sub"] != "sub-03"]

    with pytest.raises(ValueError, match="no mean FD"):
        build_analysis_cohort(_participants(), motion, exclude=[])


def _cohort_config(tmp_path):
    """participants.tsv, motion summary (sub-03 flagged) and a behaviour CSV on disk."""
    (tmp_path / "config").mkdir()
    (tmp_path / "outputs" / "qc").mkdir(parents=True)
    _participants().to_csv(
        tmp_path / "config" / "participants.tsv", sep="\t", index=False
    )
    _motion().assign(excluded=[False, True, False, False]).to_csv(
        tmp_path / "outputs" / "qc" / "motion_summary.tsv", sep="\t", index=False
    )
    pd.DataFrame(
        {
            "Sub_id": [1, 2, 4],
            "lt_psychedelics": [5, 0, 0],
            "ly_psychedelics": [1, 0, 0],
            "Meditation_index": [10, 20, 30],
            "PIQ_AMP": [1.0, np.nan, np.nan],
            "PIQ_GAP": [2.0, np.nan, np.nan],
            "PERS_Pos": [3, 4, 5],
            "PERS_Neg": [1, 2, 3],
            "education": ["Secondary", "Bachelor’s degree", "Master’s degree"],
            "residence": ["Village", "City—population over 500K", "Village"],
            "AUDIT.C_Sum": [2, 3, 4],
            "CUDIT.R_Sum": [0, 1, 2],
            "Stims_lt": [0, 0, 1],
            "Emps_lt": [1, 0, 0],
            "Diss_lt": [0, 0, 0],
        }
    ).to_csv(tmp_path / "behaviour.csv", index=False)
    return {
        "paths": {"outputs": str(tmp_path / "outputs")},
        "subjects": {
            "file": str(tmp_path / "config" / "participants.tsv"),
            "exclude": ["sub-02"],
            "behaviour_csv": str(tmp_path / "behaviour.csv"),
        },
    }


def test_load_cohort_applies_both_exclusions_and_merges_behaviour(tmp_path):
    config = _cohort_config(tmp_path)

    assert load_cohort(config)["sub"].tolist() == ["sub-01", "sub-04"]
    with_behaviour = load_cohort(config, behaviour=True)
    assert with_behaviour["meditation_hours"].tolist() == [10, 30]


def test_load_cohort_values_merges_the_chosen_columns(tmp_path):
    config = _cohort_config(tmp_path)
    folder = tmp_path / "outputs" / "confirmatory" / "h1_within_dmn"
    folder.mkdir(parents=True)
    pd.DataFrame(
        {"sub": ["sub-01", "sub-04"], "h1a": [0.1, 0.2], "h1b": [0.3, 0.4]}
    ).to_csv(folder / "group_desc-h1_values.tsv", sep="\t", index=False)

    data = load_cohort_values(config, {"confirmatory/h1_within_dmn": ["h1a"]})

    assert data["h1a"].tolist() == [0.1, 0.2]
    assert "h1b" not in data
    assert "meditation_hours" in data


def test_load_behaviour_renames_and_builds_subject_ids():
    raw = pd.DataFrame(
        {
            "X": [1, 2],
            "Sub_id": [44, 7],
            "lt_psychedelics": [20, 0],
            "ly_psychedelics": [6, 0],
            "Meditation_index": [96.0, 0.0],
            "PIQ_AMP": [5.35, float("nan")],
            "PIQ_GAP": [5.18, float("nan")],
            "PERS_Pos": [36.0, 35.0],
            "PERS_Neg": [25.0, 27.0],
            "Group": ["Users", "Non-users"],
        }
    )
    behaviour = load_behaviour(raw)
    assert list(behaviour["sub"]) == ["sub-44", "sub-07"]
    assert list(behaviour.columns) == [
        "sub",
        "lifetime_psychedelics",
        "lastyear_psychedelics",
        "meditation_hours",
        "piq_amp",
        "piq_gap",
        "pers_pos",
        "pers_neg",
    ]
    assert list(behaviour["pers_neg"]) == [25.0, 27.0]


def test_load_behaviour_rejects_duplicate_ids():
    raw = pd.DataFrame(
        {c: [1, 1] for c in ["Sub_id", "lt_psychedelics", "ly_psychedelics"]}
        | {
            c: [0.0, 0.0]
            for c in ["Meditation_index", "PIQ_AMP", "PIQ_GAP", "PERS_Pos", "PERS_Neg"]
        }
    )
    with pytest.raises(ValueError, match="duplicate"):
        load_behaviour(raw)


def test_load_behaviour_rejects_missing_pers():
    raw = pd.DataFrame(
        {c: [1, 2] for c in ["Sub_id", "lt_psychedelics", "ly_psychedelics"]}
        | {c: [0.0, 0.0] for c in ["Meditation_index", "PIQ_AMP", "PIQ_GAP"]}
    )
    with pytest.raises(ValueError, match="PERS_Neg"):
        load_behaviour(raw)


def test_sample_characteristics_summaries_and_tests():
    data = pd.DataFrame(
        {
            "group": ["users"] * 4 + ["nonusers"] * 4,
            "age": [20, 22, 24, 26, 30, 32, 34, 36],
            "sex": ["F", "F", "M", "M", "F", "M", "M", "M"],
            "mean_fd": [0.1] * 8,
            "dof_eff": [80.0] * 8,
            "n_flagged": [0, 1, 2, 3] * 2,
            "flagged_pct": [0.0, 1, 2, 3] * 2,
            "lifetime_psychedelics": [1, 2, 3, 10, 0, 0, 0, 0],
            "lastyear_psychedelics": [0, 1, 1, 2, 0, 0, 0, 0],
            "meditation_hours": [0, 5, 10, 20, 0, 0, 1, 2],
            "piq_amp": [4.0, 5, 3, 4, np.nan, np.nan, np.nan, np.nan],
            "piq_gap": [4.0] * 4 + [np.nan] * 4,
            "pers_pos": [30, 31, 32, 33, 30, 31, 32, 33],
            "pers_neg": [20, 21, 22, 23, 20, 21, 22, 23],
            "higher_education": [True, True, False, True, True, False, False, False],
            "large_city": [True] * 8,
            "audit_c": [1, 2, 3, 4, 1, 2, 3, 4],
            "cudit_r": [0, 0, 1, 2, 0, 0, 1, 2],
            "stimulants_lifetime": [0, 0, 1, 5, 0, 0, 0, 1],
            "empathogens_lifetime": [0, 1, 2, 3, 0, 0, 1, 1],
            "dissociatives_lifetime": [0] * 8,
        }
    )
    table = sample_characteristics(data).set_index("variable")
    assert table.loc["higher_education", ["users_a", "nonusers_a"]].tolist() == [3, 1]
    assert table.loc["higher_education", "test"] == "chi2"
    assert table.loc["audit_c", "p"] == pytest.approx(1.0)
    assert table.loc["n", ["users_a", "nonusers_a"]].tolist() == [4, 4]
    assert table.loc[
        "sex", ["users_a", "users_b", "nonusers_a", "nonusers_b"]
    ].tolist() == [2, 2, 1, 3]
    assert table.loc["age", "users_a"] == 23 and table.loc[
        "age", "users_b"
    ] == pytest.approx(np.std([20, 22, 24, 26], ddof=1))
    assert table.loc["lifetime_psychedelics", "users_a"] == 2.5  # median
    assert table.loc["lifetime_psychedelics", "users_b"] == 3.0  # IQR, 1.75 to 4.75
    assert np.isnan(table.loc["piq_amp", "nonusers_a"]) and np.isnan(
        table.loc["piq_amp", "p"]
    )
    assert table.loc["age", "test"] == "welch" and 0 < table.loc["age", "p"] < 0.05
    assert table.loc["pers_pos", "p"] == pytest.approx(1.0)


def test_load_matching_binarises_education_and_residence():
    raw = pd.DataFrame(
        {
            "Sub_id": [3, 12],
            "education": ["Secondary", "Master’s degree"],
            "residence": ["City—population over 500K", "Village"],
            "AUDIT.C_Sum": [2, 5],
            "CUDIT.R_Sum": [0, 3],
            "Stims_lt": [0, 4],
            "Emps_lt": [1, 0],
            "Diss_lt": [0, 0],
        }
    )
    matching = load_matching(raw)
    assert list(matching["sub"]) == ["sub-03", "sub-12"]
    assert list(matching["higher_education"]) == [False, True]
    assert list(matching["large_city"]) == [True, False]
    assert list(matching["audit_c"]) == [2, 5]


def test_load_matching_rejects_missing_columns():
    with pytest.raises(ValueError, match="residence"):
        load_matching(pd.DataFrame({"Sub_id": [1], "education": ["Secondary"]}))
