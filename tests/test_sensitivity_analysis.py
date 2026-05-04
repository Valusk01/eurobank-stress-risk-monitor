from src.models.sensitivity_analysis import DEFAULT_LOSS_GIVEN_NPL_GRID


def test_default_loss_given_npl_grid_is_ordered() -> None:
    assert DEFAULT_LOSS_GIVEN_NPL_GRID == sorted(DEFAULT_LOSS_GIVEN_NPL_GRID)
    assert min(DEFAULT_LOSS_GIVEN_NPL_GRID) > 0
    assert max(DEFAULT_LOSS_GIVEN_NPL_GRID) < 1
