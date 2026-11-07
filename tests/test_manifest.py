import hashlib

import pytest

from psychedelics_rs_fc.manifest import compare_manifests, file_sha256, manifest_rows


def _write(path, content: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def test_file_sha256_matches_hashlib(tmp_path):
    path = _write(tmp_path / "a.bin", b"x" * 3_000_000)
    assert (
        file_sha256(path, chunk_size=1000)
        == hashlib.sha256(b"x" * 3_000_000).hexdigest()
    )


def test_manifest_rows_relative_paths_and_sizes(tmp_path):
    files = [
        _write(tmp_path / "sub-02" / "func" / "b.tsv", b"22"),
        _write(tmp_path / "sub-01" / "func" / "a.tsv", b"1"),
    ]
    rows = manifest_rows("fmriprep", tmp_path, files)
    assert list(rows["path"]) == ["sub-01/func/a.tsv", "sub-02/func/b.tsv"]
    assert list(rows["bytes"]) == [1, 2]
    assert (rows["source"] == "fmriprep").all()


def test_manifest_rows_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="input file not found"):
        manifest_rows("fmriprep", tmp_path, [tmp_path / "absent.nii.gz"])


def test_compare_manifests_reports_missing_extra_and_changed(tmp_path):
    a = _write(tmp_path / "a.tsv", b"a")
    b = _write(tmp_path / "b.tsv", b"b")
    recorded = manifest_rows("fmriprep", tmp_path, [a, b])
    assert compare_manifests(recorded, recorded).empty

    b.write_bytes(b"changed")
    c = _write(tmp_path / "c.tsv", b"c")
    a.unlink()
    current = manifest_rows("fmriprep", tmp_path, [b, c])
    diff = compare_manifests(recorded, current)
    assert dict(zip(diff["path"], diff["status"])) == {
        "a.tsv": "missing",
        "b.tsv": "changed",
        "c.tsv": "extra",
    }
