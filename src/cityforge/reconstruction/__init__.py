"""Draft reconstruction from a reviewed footprint and paired 1 m grids."""

import numpy as np
import shapely

from cityforge.contracts.base import require

from .evaluation import evaluate
from .surface import fit


def reconstruct(plan, z):
    """Plan in metres relative to raster NW corner, north positive."""
    require(
        plan.geom_type == "Polygon" and plan.is_valid and not plan.is_empty,
        "invalid plan",
    )
    require(z.ndim == 2 and np.isfinite(z).all(), "missing heights")
    require(
        shapely.box(0, -z.shape[0], z.shape[1], 0).covers(plan), "incomplete coverage"
    )
    rows, cols = np.indices(z.shape)
    xy = np.stack([cols + 0.5, -rows - 0.5], axis=-1)
    inside = shapely.contains_xy(plan, *np.moveaxis(xy, -1, 0))
    core = shapely.contains_xy(plan.buffer(-1.5), *np.moveaxis(xy, -1, 0))
    require(core.sum() >= 12, "insufficient interior")
    # Five spatial folds. Every cell is tested once, even mixed wall returns.
    folds = (rows // 2 + 2 * (cols // 2)) % 5
    predicted = np.full(z.shape, np.nan)
    flat = predicted.copy()
    for fold in range(5):
        training = inside & (folds != fold)
        test = inside & ~training
        surface = fit(plan, xy[training], z[training])
        predicted[test] = surface.predict(xy[test])
        flat[test] = np.median(z[training])
    scores = {
        name: {"surface": evaluate(z, predicted, mask), "flat": evaluate(z, flat, mask)}
        for name, mask in [("all", inside), ("core", core), ("edge", inside & ~core)]
    }
    final = fit(plan, xy[inside], z[inside])
    mesh = final.mesh()
    samples = np.column_stack([xy[inside], z[inside], predicted[inside], flat[inside]])
    return mesh, scores, samples


def sensitivity(plan, z):
    """Diagnostic only. Never shift the footprint used for fitting."""
    from shapely.affinity import translate

    rows, cols = np.indices(z.shape)
    results = []
    for de, dn in [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]:
        offset = translate(plan, xoff=de, yoff=dn)
        require(
            shapely.box(0, -z.shape[0], z.shape[1], 0).covers(offset),
            "missing shift coverage",
        )
        mask = shapely.contains_xy(offset, cols + 0.5, -rows - 0.5)
        values = z[mask]
        results.append(
            {
                "east_m": de,
                "north_m": dn,
                "count": int(values.size),
                "below_2m": int((values < 2).sum()),
                "peak_m": float(values.max()),
                "median_m": float(np.median(values)),
            }
        )
    return results
