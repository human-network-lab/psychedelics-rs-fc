from psychedelics_rs_fc.registered import (
    COVARIATES,
    FAMILIES,
    FOLDERS,
    H3_SEEDS,
    H4_SEEDS,
    ONE_TAILED,
)


def test_registered_families_cover_the_twelve_confirmatory_outcomes():
    outcomes = [outcome for _, family in FAMILIES.values() for outcome in family]
    assert len(outcomes) == 12 and len(set(outcomes)) == 12
    assert set(FOLDERS) == set(FAMILIES)
    assert H3_SEEDS == FAMILIES["h3"][1]
    assert list(H4_SEEDS) == FAMILIES["h4"][1]
    assert set(ONE_TAILED) <= set(FAMILIES["h4"][1])
    assert COVARIATES == ["age", "sex", "mean_fd"]
