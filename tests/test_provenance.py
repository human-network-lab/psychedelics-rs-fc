import json

from psychedelics_rs_fc.provenance import (
    config_chain,
    git_state,
    stage_record,
    update_provenance,
)


def test_config_chain_follows_base(tmp_path):
    (tmp_path / "config").mkdir()
    base = tmp_path / "config" / "config.yaml"
    base.write_text("paths:\n  outputs: outputs/\n")
    variant = tmp_path / "config" / "fd03.yaml"
    variant.write_text("base: config/config.yaml\npaths:\n  outputs: outputs_fd03/\n")
    assert config_chain(variant, tmp_path) == [variant, base]
    assert config_chain(base, tmp_path) == [base]


def test_git_state_outside_a_repository(tmp_path):
    assert git_state(tmp_path) == {"commit": None, "dirty": False}


def test_stage_record_and_update_replace_the_stage(tmp_path):
    config = tmp_path / "config.yaml"
    config.write_text("paths:\n  outputs: outputs/\n")
    record = stage_record("qc", tmp_path, config)
    assert record["stage"] == "qc"
    assert record["config"][0]["path"] == str(config)
    assert len(record["config"][0]["sha256"]) == 64
    assert "nilearn" in record["packages"]

    out = tmp_path / "outputs"
    update_provenance(out, record)
    update_provenance(out, {**record, "python": "replaced"})
    update_provenance(out, {**record, "stage": "fc"})
    entries = json.loads((out / "provenance.json").read_text())
    assert sorted(entries) == ["fc", "qc"]
    assert entries["qc"]["python"] == "replaced"
