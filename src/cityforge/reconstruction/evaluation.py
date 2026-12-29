"""Height errors on a fixed set of held-out raster cells."""

import numpy as np


def evaluate(
    observed: np.ndarray, predicted: np.ndarray, mask: np.ndarray
) -> dict[str, int | float]:
    """Score aligned height grids in metres. Positive bias means overprediction.

    The caller supplies the same boolean holdout mask for each model. Reject
    missing predictions within it so a model cannot drop inconvenient samples.
    Values outside the mask, including no-data cells, do not affect the score.
    """
    if any(np.ma.isMaskedArray(a) for a in (observed, predicted, mask)):
        raise ValueError("use plain grids and an explicit holdout mask")
    if mask.ndim != 2 or mask.dtype != np.bool_:
        raise ValueError("expected a two-dimensional boolean holdout mask")
    if not mask.any():
        raise ValueError("empty holdout")
    for grid in (observed, predicted):
        if grid.shape != mask.shape or grid.dtype.kind not in "iuf":
            raise ValueError("expected real height grids matching the holdout mask")

    # Convert before subtraction to avoid wraparound in integer rasters.
    with np.errstate(over="ignore", invalid="ignore"):
        error = predicted[mask].astype(np.float64) - observed[mask].astype(np.float64)
        if not np.isfinite(error).all():
            raise ValueError("non-finite height or residual in the holdout")
        absolute = np.abs(error)
        metrics = {
            "mae_m": float(absolute.mean()),
            "rmse_m": float(np.sqrt(np.mean(error**2))),
            "bias_m": float(error.mean()),
            "p90_abs_m": float(np.percentile(absolute, 90, method="linear")),
        }
    if not all(np.isfinite(value) for value in metrics.values()):
        raise ValueError("non-finite height metric")
    return {"count": int(error.size), **metrics}
