import pytest

from psychedelics_rs_fc.config import load_config


def test_load_config_reads_yaml(tmp_path):
    config_path = tmp_path / "config.yaml"
    config_path.write_text("project:\n  name: test-project\npaths:\n  fmriprep: /data/fmriprep\n")

    config = load_config(config_path)

    assert config["project"]["name"] == "test-project"
    assert config["paths"]["fmriprep"] == "/data/fmriprep"


def test_load_config_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="config.template.yaml"):
        load_config(tmp_path / "does_not_exist.yaml")
