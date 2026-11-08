import zipfile

import pytest

from psychedelics_rs_fc.deposit import copy_files, select_files, write_zip
from psychedelics_rs_fc.manifest import file_sha256


def _write(path, content: bytes = b"x"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


@pytest.fixture
def repo(tmp_path):
    for name in [
        "outputs/provenance.json",
        "outputs/fc/sub-001_task-rest_fc.tsv",
        "outputs/seed_fc/sub-001_task-rest_seed-PCC_seedfc.tsv",
        "outputs/confirmatory/h1/group_desc-h1_values.tsv",
        "outputs/confirmatory/h3/wholebrain/group_seed-PCC_tstat.nii.gz",
        "outputs/qc/motion_summary.tsv",
        "outputs/qc/motion_matched_sample.tsv",
        "outputs/qc/carpet.png",
        "outputs/cleaned/sub-001_bold.nii.gz",
        "outputs/timeseries/sub-001_timeseries.tsv",
        "outputs/seed_voxel/sub-001_seedfc.nii.gz",
        "outputs/run.log",
        "outputs_fd05/qc/motion_summary.tsv",
        "outputs_fd05/qc/motion_matched_sample.tsv",
        "outputs_fd05/confirmatory/h1/group_desc-h1a_stats.tsv",
        "outputs_fd05/confirmatory/h3/wholebrain/group_seed-PCC_tstat.nii.gz",
        "outputs_fd05/fc/sub-001_task-rest_fc.tsv",
        "outputs_fd05/_previous/qc/motion_summary.tsv",
        "config/participants.tsv",
    ]:
        _write(tmp_path / name, name.encode())
    return tmp_path


def _relative(files, root):
    return {path.relative_to(root).as_posix() for path in files}


def test_select_files_takes_matrices_and_group_files_of_the_primary_run(repo):
    selected = _relative(select_files(repo), repo)
    assert {
        "outputs/provenance.json",
        "outputs/fc/sub-001_task-rest_fc.tsv",
        "outputs/seed_fc/sub-001_task-rest_seed-PCC_seedfc.tsv",
        "outputs/confirmatory/h1/group_desc-h1_values.tsv",
        "outputs/confirmatory/h3/wholebrain/group_seed-PCC_tstat.nii.gz",
        "outputs/qc/motion_summary.tsv",
    } <= selected


def test_select_files_leaves_out_single_participant_images_series_and_logs(repo):
    selected = _relative(select_files(repo), repo)
    for name in [
        "outputs/cleaned/sub-001_bold.nii.gz",
        "outputs/timeseries/sub-001_timeseries.tsv",
        "outputs/seed_voxel/sub-001_seedfc.nii.gz",
        "outputs/qc/carpet.png",
        "outputs/run.log",
    ]:
        assert name not in selected


def test_select_files_takes_only_tables_of_the_variants(repo):
    variant = {
        name
        for name in _relative(select_files(repo), repo)
        if name.startswith("outputs_fd05/")
    }
    assert variant == {
        "outputs_fd05/qc/motion_summary.tsv",
        "outputs_fd05/confirmatory/h1/group_desc-h1a_stats.tsv",
    }


def test_select_files_adds_participant_tier_only_on_request(repo):
    tier = {
        "config/participants.tsv",
        "outputs/qc/motion_matched_sample.tsv",
        "outputs_fd05/qc/motion_matched_sample.tsv",
    }
    assert not tier & _relative(select_files(repo), repo)
    assert tier <= _relative(select_files(repo, with_participants=True), repo)


def test_select_files_needs_the_primary_outputs(tmp_path):
    with pytest.raises(FileNotFoundError, match="outputs folder not found"):
        select_files(tmp_path)


def test_copy_files_keeps_layout_and_records_checksums(repo, tmp_path):
    files = select_files(repo)
    out_dir = tmp_path / "deposit" / "derivatives"
    manifest = copy_files(repo, files, out_dir)
    assert set(manifest["path"]) == _relative(files, repo)
    assert set(manifest["source"]) == {"outputs", "outputs_fd05"}
    row = manifest.set_index("path").loc["outputs/qc/motion_summary.tsv"]
    copied = out_dir / "outputs" / "qc" / "motion_summary.tsv"
    assert copied.read_bytes() == b"outputs/qc/motion_summary.tsv"
    assert row["sha256"] == file_sha256(copied)


def test_copy_files_refuses_an_existing_folder(repo, tmp_path):
    out_dir = tmp_path / "deposit"
    out_dir.mkdir()
    with pytest.raises(FileExistsError, match="remove it first"):
        copy_files(repo, select_files(repo), out_dir)


def test_write_zip_gives_the_same_archive_for_the_same_files(repo, tmp_path):
    out_dir = tmp_path / "deposit" / "derivatives"
    copy_files(repo, select_files(repo), out_dir)
    first = write_zip(out_dir, tmp_path / "first.zip")
    (out_dir / "outputs" / "qc" / "motion_summary.tsv").touch()  # new mtime only
    second = write_zip(out_dir, tmp_path / "second.zip")
    assert first.read_bytes() == second.read_bytes()
    names = zipfile.ZipFile(first).namelist()
    assert "derivatives/outputs/qc/motion_summary.tsv" in names
    assert names == sorted(names)
