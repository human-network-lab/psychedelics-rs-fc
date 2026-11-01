import pytest

from psychedelics_rs_fc.config import CONFIG_ENV_VAR, load_config, merge_config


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


def test_merge_config_overrides_nested_keys_and_replaces_lists():
    base = {"paths": {"outputs": "outputs/", "fmriprep": "/data"}, "exclude": ["a"]}
    overrides = {"paths": {"outputs": "outputs_n67/"}, "exclude": []}

    merged = merge_config(base, overrides)

    assert merged == {
        "paths": {"outputs": "outputs_n67/", "fmriprep": "/data"},
        "exclude": [],
    }
    assert base["paths"]["outputs"] == "outputs/"  # inputs untouched


def test_load_config_inherits_from_base(tmp_path):
    base_path = tmp_path / "config.yaml"
    base_path.write_text(
        "paths:\n  fmriprep: /data\n  outputs: outputs/\n"
        "preprocessing:\n  fd_threshold: 0.3\n  tr_seconds: 1.2\n"
    )
    variant_path = tmp_path / "variant.yaml"
    variant_path.write_text(
        f"base: {base_path}\npaths:\n  outputs: outputs_fd05/\n"
        "preprocessing:\n  fd_threshold: 0.5\n"
    )

    config = load_config(variant_path)

    assert config["paths"] == {"fmriprep": "/data", "outputs": "outputs_fd05/"}
    assert config["preprocessing"] == {"fd_threshold": 0.5, "tr_seconds": 1.2}
    assert "base" not in config


def test_load_config_base_cycle_raises(tmp_path):
    a, b = tmp_path / "a.yaml", tmp_path / "b.yaml"
    a.write_text(f"base: {b}\n")
    b.write_text(f"base: {a}\n")
    with pytest.raises(ValueError, match="cycle"):
        load_config(a)


def test_committed_variants_load_on_top_of_template(tmp_path, monkeypatch):
    # every committed variant must name an existing base key structure
    from pathlib import Path

    import yaml

    root = Path(__file__).resolve().parents[1]
    template = yaml.safe_load((root / "config" / "config.template.yaml").read_text())
    for variant in sorted((root / "config" / "variants").glob("*.yaml")):
        overrides = yaml.safe_load(variant.read_text())
        assert overrides.pop("base") == "config/config.yaml"
        for section, values in overrides.items():
            assert section in template, f"{variant.name}: unknown section {section}"
            for key in values:
                assert key in template[section], f"{variant.name}: {section}.{key}"
