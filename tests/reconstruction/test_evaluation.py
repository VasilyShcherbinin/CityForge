import json
from math import sqrt

import numpy as np
import pytest

from cityforge.reconstruction.evaluation import evaluate


def test_holdout_errors_and_bias_sign():
    observed = np.array([[6.0, 10.0, 2.0], [9.0, np.nan, 5.0]])
    predicted = np.array([[4.0, 11.0, 2.0], [12.0, np.inf, -300.0]])
    mask = np.array([[True, True, True], [True, False, False]])
    result = evaluate(observed, predicted, mask)
    assert json.loads(json.dumps(result, allow_nan=False)) == pytest.approx(
        {
            "count": 4,
            "mae_m": 1.5,
            "rmse_m": sqrt(3.5),
            "bias_m": 0.5,
            "p90_abs_m": 2.7,
        }
    )


def test_single_cell_unsigned_baseline():
    observed = np.array([[180, 20]], dtype=np.uint8)
    mask = np.array([[True, False]])
    model = evaluate(observed, observed, mask)
    baseline = evaluate(observed, np.full_like(observed, 20), mask)
    assert model["count"] == baseline["count"] == 1
    assert model["rmse_m"] == 0
    assert baseline["bias_m"] == -160
    assert baseline["p90_abs_m"] == 160


@pytest.mark.parametrize(
    "mask",
    [
        np.zeros((2, 2), dtype=bool),
        np.ones((2, 2), dtype=int),
        np.ones((2, 1), dtype=bool),
        np.ones(4, dtype=bool),
    ],
)
def test_invalid_mask(mask):
    heights = np.zeros((2, 2))
    with pytest.raises(ValueError):
        evaluate(heights, heights, mask)


def test_masked_predictions_cannot_remove_holdout_cells():
    heights = np.zeros((1, 2))
    prediction = np.ma.array(heights, mask=[[False, True]])
    with pytest.raises(ValueError, match="plain grids"):
        evaluate(heights, prediction, np.ones_like(heights, dtype=bool))


@pytest.mark.parametrize("bad", [np.nan, np.inf, -np.inf, 1e300])
def test_reject_missing_or_unscorable_cells(bad):
    mask = np.ones((1, 2), dtype=bool)
    heights = np.zeros((1, 2))
    invalid = np.array([[1, bad]])
    with pytest.raises(ValueError, match="non-finite"):
        evaluate(invalid, heights, mask)
    with pytest.raises(ValueError, match="non-finite"):
        evaluate(heights, invalid, mask)
