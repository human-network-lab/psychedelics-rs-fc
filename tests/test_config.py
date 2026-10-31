import pytest

from psychedelics_rs_fc.config import CONFIG_ENV_VAR, load_config


def test_load_config_reads_yaml(tmp_path):
    config_path = tmp_path / "config.yaml"
    config_path.write_text(
        "project:\n  name: test-project\npaths:\n  fmriprep: /data/fmriprep\n"
    )

    config = load_config(config_path)

    assert config["project"]["name"] == "test-project"
    assert config["paths"]["fmriprep"] == "/data/fmriprep"


def test_load_config_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="config.template.yaml"):
        load_config(tmp_path / "does_not_exist.yaml")


def test_load_config_uses_environment_variable_when_no_path_given(
    tmp_path, monkeypatch
):
    config_path = tmp_path / "config_fd03.yaml"
    config_path.write_text(
        "preprocessing:\n  fd_threshold: 0.3\npaths:\n  outputs: outputs_fd03/\n"
    )
    monkeypatch.setenv(CONFIG_ENV_VAR, str(config_path))

    config = load_config()

    assert config["preprocessing"]["fd_threshold"] == 0.3
    assert config["paths"]["outputs"] == "outputs_fd03/"


def test_load_config_explicit_path_wins_over_environment_variable(
    tmp_path, monkeypatch
):
    env_path = tmp_path / "env.yaml"
    env_path.write_text("project:\n  name: from-env\n")
    arg_path = tmp_path / "arg.yaml"
    arg_path.write_text("project:\n  name: from-arg\n")
    monkeypatch.setenv(CONFIG_ENV_VAR, str(env_path))

    assert load_config(arg_path)["project"]["name"] == "from-arg"
