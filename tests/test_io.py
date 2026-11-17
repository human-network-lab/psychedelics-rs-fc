import pandas as pd
import pytest

from psychedelics_rs_fc.io import (
    UPSTREAM_FOLDERS,
    find_subjects,
    link_upstream,
    make_filename,
    read_fc,
    read_seed_fc,
    read_timeseries,
    read_values,
    write_table,
)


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


def test_link_upstream_links_every_folder(tmp_path):
    upstream = tmp_path / "outputs_fd05"
    for name in UPSTREAM_FOLDERS:
        (upstream / name).mkdir(parents=True)
    (upstream / "fc" / "x.tsv").write_text("1")
    variant = tmp_path / "outputs_n67"

    links = link_upstream(variant, upstream)
    link_upstream(variant, upstream)  # idempotent

    assert [link.name for link in links] == list(UPSTREAM_FOLDERS)
    assert all(link.is_symlink() for link in links)
    assert (variant / "fc" / "x.tsv").read_text() == "1"


def test_link_upstream_refuses_to_replace_a_real_folder(tmp_path):
    upstream = tmp_path / "outputs"
    for name in UPSTREAM_FOLDERS:
        (upstream / name).mkdir(parents=True)
    variant = tmp_path / "outputs_fd03"
    (variant / "confounds").mkdir(parents=True)

    with pytest.raises(FileExistsError):
        link_upstream(variant, upstream)


def test_link_upstream_missing_source_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        link_upstream(tmp_path / "variant", tmp_path / "missing")


def test_write_table_names_the_file_and_round_trips(tmp_path, capsys):
    values = pd.DataFrame({"sub": ["sub-01"], "h1a": [0.5]})
    path = write_table(values, tmp_path, index=False, desc="h1", suffix="values")
    assert path.name == "group_desc-h1_values.tsv"
    assert "wrote" in capsys.readouterr().out
    pd.testing.assert_frame_equal(read_values(tmp_path, "h1"), values)

    stats = pd.DataFrame({"cohens_d": [0.1]}, index=pd.Index(["h1a"], name="outcome"))
    path = write_table(stats, tmp_path, seed="caudate", desc="smnb", suffix="stats")
    assert path.name == "group_seed-caudate_desc-smnb_stats.tsv"
    assert pd.read_csv(path, sep="\t", index_col="outcome").index.tolist() == ["h1a"]


def test_readers_follow_the_naming_grammar(tmp_path):
    for folder in ("fc", "timeseries", "seed_fc"):
        (tmp_path / folder).mkdir()
    fc = pd.DataFrame([[1.0, 0.2], [0.2, 1.0]], index=["a", "b"], columns=["a", "b"])
    fc.to_csv(
        tmp_path / "fc" / "sub-003_task-rest_atlas-x_metric-pearson_fc.tsv", sep="\t"
    )
    pd.testing.assert_frame_equal(read_fc(tmp_path, "sub-03", "x"), fc)

    ts = pd.DataFrame({"a": [0.0, 1.0], "b": [1.0, 0.0]})
    ts.to_csv(
        tmp_path / "timeseries" / "sub-003_task-rest_atlas-x_timeseries.tsv",
        sep="\t",
        index=False,
    )
    pd.testing.assert_frame_equal(read_timeseries(tmp_path, "sub-03", "x"), ts)

    seed = pd.DataFrame({"target": ["t1"], "target_set": ["s"], "z": [0.3]})
    seed.to_csv(
        tmp_path
        / "seed_fc"
        / "sub-003_task-rest_seed-mPFC_atlas-x_metric-pearson_seedfc.tsv",
        sep="\t",
        index=False,
    )
    assert read_seed_fc(tmp_path, "sub-03", "mPFC", "x").index.tolist() == ["t1"]


def test_link_upstream_links_only_the_listed_folders(tmp_path):
    upstream = tmp_path / "outputs"
    for name in UPSTREAM_FOLDERS:
        (upstream / name).mkdir(parents=True)
    variant = tmp_path / "outputs_tpl2009c"

    links = link_upstream(variant, upstream, ("confounds", "cleaned"))

    assert [link.name for link in links] == ["confounds", "cleaned"]
    assert not (variant / "fc").exists()
