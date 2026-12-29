"""Fit reviewed, site-specific architectural masks to measured above-ground heights."""

import json

import numpy as np
from scipy.stats import theilslopes

from cityforge.compiler.artifacts import ROOT, digest
from cityforge.contracts.base import require
from cityforge.reconstruction.sites import SITES

# Offline calibration for the exact outlines below, never for other coordinates.
# Reproduce with plan, _, _ = reconstruction.sites.load_site(site, grid_dir).
# Given the outer ring q in lon/lat including closure, the coefficients are
# np.linalg.lstsq(np.c_[q-q[0],np.ones(len(q))], plan.exterior.coords,
#                rcond=None)[0].round(8)
# Maximum vertex deviation from the OSTN15 result was under 0.0001 m at both sites.
_CALIBRATION = {
    "st_marys": (
        "56cbfcd98c180d5bb4d44d56d5f6c7ddcdb333360d1dbb1fde94800e0d8e6095",
        [
            [70315.61159022, 579.39280332],
            [-910.33088779, 111202.72741222],
            [20.15553245, -22.35751804],
        ],
    ),
    "bargate": (
        "057bc782e94f15358178d48b0acd74292c0ef0932e15be5a22dc1d7bb4e54d6b",
        [
            [70314.81298256, 567.51523851],
            [-896.82297476, 111201.95385760],
            [15.31643725, -13.53800982],
        ],
    ),
}


def _samples(values, name):
    require(values.size >= 5, f"insufficient samples for {name}")
    return {
        "count": int(values.size),
        "p10_p90_m": np.percentile(values, [10, 90]).round(3).tolist(),
    }


def _church(plan, x, y, h):
    # OSM way 185281223 v8. The straight aisle before the transept provides
    # paired roof slopes uncontaminated by the tower or the cross roof.
    half = (plan[2, 1] - plan[3, 1]) / 2
    run = (x > plan[7, 0]) & (x < plan[8, 0])
    distance = np.abs(y)
    aisles = h[run & (distance > half + 0.75) & (distance < -plan[7, 1] - 0.75)]
    slopes = run & (distance > 0.75) & (distance < half - 1)
    # Use two-metre strip maxima for the sampled ridge. Extrapolate the
    # robust slope to the wall line because 1 m edge pixels mix two roofs.
    strips = np.floor((x - plan[7, 0]) / 2)
    core = run & (distance < 2)
    ridge_samples = np.array(
        [h[core & (strips == i)].max() for i in np.unique(strips[core])]
    )
    bands = {
        "ridge": _samples(ridge_samples, "ridge"),
        "aisle_height": _samples(aisles, "aisle"),
        "slope_heights": _samples(h[slopes], "roof slopes"),
    }
    ridge = np.median(ridge_samples)
    gradient, intercept, *_ = theilslopes(h[slopes], distance[slopes], method="joint")
    eaves = intercept + gradient * half
    aisle = np.median(aisles)
    require(0 < aisle < eaves < ridge, "unresolved aisle or pitched roof")

    # Approximate square at SW projection. Side strips avoid the centre of
    # the spire. Discard near-ground and adjacent roof returns below ridge.
    tower_width = plan[6, 0] - plan[5, 0]
    dx = np.abs(x - (plan[6, 0] + plan[5, 0]) / 2)
    dy = np.abs(y - (plan[4, 1] + plan[5, 1]) / 2)
    tower = (dx < tower_width / 2) & (dy < tower_width / 2)
    sides = h[tower & (dx > tower_width / 2 - 1.4) & (h > ridge)]
    bands["tower_height"] = _samples(sides, "tower sides")
    bands["tower_all"] = _samples(h[tower], "tower")
    # Require a second high sample to support the highest cell. A lone
    # spike cannot establish an apex in a one-metre last-return raster.
    pair = np.sort(h[tower])[-2:]
    peak = pair[1] if pair[1] - pair[0] < 1 else pair[0]
    shoulder = np.median(sides)
    require(ridge < shoulder < peak, "unresolved spire")
    return {
        "ridge": ridge,
        "eaves": eaves,
        "aisle_height": aisle,
        "tower_height": shoulder,
        "peak": peak,
        "width": 2 * half,
        "length": plan[15, 0],
        "tower_width": tower_width,
    }, {
        "samples": bands,
        "slope_rise_per_m": round(float(-gradient), 3),
        "tower_top_pair_m": pair.tolist(),
        "uncertainty": [
            "Eaves extrapolate interior slopes to the mapped west-front width.",
            "Tower shoulder is a weak proxy from side strips with mixed returns.",
            "The highest supported cell can miss a narrow finial.",
        ],
    }


def _gate(plan, x, y, h):
    # OSM way 27050359 v14. Exclude tapering northern projections and mixed
    # edge cells from the main roof. Use a high quantile for the upper mass.
    width = plan[4, 0]
    depth = plan[:, 1].max()
    main = h[(x > 1.5) & (x < width - 1.5) & (y > 1) & (y < plan[1, 1])]
    bands = {"wall_height": _samples(main, "gate roof"), "all": _samples(h, "gate")}
    wall = np.median(main)
    peak = np.percentile(h, 98)
    require(0 < wall < peak, "unresolved gate heights")
    return {"width": width, "depth": depth, "wall_height": wall, "peak": peak}, {
        "samples": bands,
        "observed_max_m": float(h.max()),
        "uncertainty": [
            "The main roof median approximates wall height.",
            "The 98th percentile suppresses isolated high cells and may miss battlements.",
            "Overhead cells do not constrain passage openings.",
        ],
    }


def fit(site: str) -> dict:
    """Estimate parameters in metres using all observed cells, without holdout claims."""
    require(site in _CALIBRATION, "unknown architectural site")
    folder = ROOT / "demo/reconstruction" / site
    report = json.loads((folder / "report.json").read_text())
    path = folder / "cells.json"
    outline = ROOT / "studies" / SITES[site][1] / "footprint.geojson"
    expected, matrix = _CALIBRATION[site]
    require(
        digest(outline) == expected == report["sha256"]["footprint.geojson"],
        "outline requires recalibration",
    )
    require(
        report["site"] == site and digest(path) == report["cells_sha256"],
        "mismatched observations",
    )
    q = np.array(json.loads(outline.read_text())["geometry"]["coordinates"][0])
    plan = np.c_[q - q[0], np.ones(len(q))] @ matrix
    # The cell columns after observed height are held-out predictions, unused.
    cells = np.array(json.loads(path.read_text()), dtype=float)
    require(
        cells.ndim == 2 and cells.shape[1] == 5 and np.isfinite(cells[:, :3]).all(),
        "invalid observations",
    )
    if site == "st_marys":
        direction = plan[8] - plan[7]
        origin = (plan[2] + plan[3]) / 2
        estimator = _church
    else:
        direction = plan[4] - plan[2]
        origin = plan[2]
        estimator = _gate
    axis = direction / np.linalg.norm(direction)
    rotation = np.array([axis, [-axis[1], axis[0]]]).T
    x, y = ((cells[:, :2] - origin) @ rotation).T
    params, details = estimator((plan - origin) @ rotation, x, y, cells[:, 2])
    return {
        "params": {key: round(float(value), 3) for key, value in params.items()},
        "diagnostics": {
            "origin_xy_m": origin.round(6).tolist(),
            "axis_xy": axis.round(8).tolist(),
            "cells_sha256": report["cells_sha256"],
            "footprint_sha256": expected,
            "cell_count": len(cells),
            **details,
        },
    }
