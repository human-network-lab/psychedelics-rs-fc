from psychedelics_rs_fc.io import find_subjects, make_filename


def test_confound_regressors_filename():
    assert (
        make_filename(sub="7", desc="confounds", suffix="regressors")
        == "sub-007_task-rest_desc-confounds_regressors.tsv"
    )


def test_parcel_timeseries_filename():
    assert (
        make_filename(sub="7", atlas="schaefer200-17networks", suffix="timeseries")
        == "sub-007_task-rest_atlas-schaefer200-17networks_timeseries.tsv"
    )


def test_fc_matrix_filename():
    assert (
        make_filename(
            sub="7", atlas="schaefer200-17networks", metric="pearson", suffix="fc"
        )
        == "sub-007_task-rest_atlas-schaefer200-17networks_metric-pearson_fc.tsv"
    )


def test_seed_timeseries_filename():
    assert (
        make_filename(sub="7", seed="amygdala", suffix="timeseries")
        == "sub-007_task-rest_seed-amygdala_timeseries.tsv"
    )


def test_seed_to_parcel_fc_filename():
    assert (
        make_filename(
            sub="7",
            seed="caudate",
            atlas="schaefer200-17networks",
            metric="pearson",
            suffix="seedfc",
        )
        == "sub-007_task-rest_seed-caudate_atlas-schaefer200-17networks_metric-pearson_seedfc.tsv"
    )


def test_group_level_filename():
    assert (
        make_filename(sub=None, task=None, desc="h1a", suffix="stats")
        == "group_desc-h1a_stats.tsv"
    )


def test_accepts_sub_prefix():
    assert (
        make_filename(sub="sub-01", suffix="timeseries")
        == "sub-001_task-rest_timeseries.tsv"
    )


def test_accepts_int_subject_id():
    assert (
        make_filename(sub=1, suffix="timeseries") == "sub-001_task-rest_timeseries.tsv"
    )


def test_find_subjects_lists_sorted_subject_folders(tmp_path):
    for name in ["sub-02", "sub-01", "logs"]:
        (tmp_path / name).mkdir()
    (tmp_path / "sub-03.html").write_text("")
    assert [p.name for p in find_subjects(tmp_path)] == ["sub-01", "sub-02"]


def test_find_subjects_single_subject(tmp_path):
    assert find_subjects(tmp_path, "sub-07") == [tmp_path / "sub-07"]
