"""Generate alternative roof envelopes for review without touching the release GLB."""

import numpy as np
import shapely as sh

from cityforge.scene.details import Assembly

from .district import BASE, edges, facade, sheet
from .review import cells, roof_check
from .roofs import _pitch


def fit(p, x, y, z):
    """Choose a flat roof or one of two ridge directions using training cells only."""
    rect = p.minimum_rotated_rectangle
    _, u, _ = max(edges(rect.exterior), key=lambda e: e[2])
    level = float(np.median(z))
    best = float(np.median(abs(z - level)))
    result = {"shape": "flat", "eave": round(level, 2)}
    for axis in [u, np.array([-u[1], u[0]])]:
        offset = axis @ np.array(rect.centroid.coords[0])
        half = max(abs(np.array(rect.exterior.coords) @ axis - offset))
        profile = 1 - abs(np.c_[x, y] @ axis - offset) / half
        for rise in [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]:
            eave = float(np.median(z - profile * rise))
            loss = float(np.median(abs(z - eave - profile * rise))) + 0.12
            if loss < best and eave >= 2.6:
                best = loss
                result = {
                    "shape": "gable",
                    "axis": axis.tolist(),
                    "offset": float(offset),
                    "half": float(half),
                    "eave": round(eave, 2),
                    "rise": rise,
                }
    return result


def candidate(p, recipe, tags):
    m = Assembly()
    eave = recipe["eave"]
    levels = tags.get("building:levels", "")
    count = (
        int(levels)
        if levels.isdigit() and 2.2 * int(levels) <= eave <= 5 * int(levels)
        else max(1, round(eave / 3.2))
    )
    color = (
        (156, 86, 62) if tags.get("building:material") == "brick" else (192, 168, 135)
    )
    facade(m, sh.orient_polygons(p), eave, count, False, False, color, False)
    if recipe["shape"] == "flat":
        m.group = "Roofs"
        sheet(m, p, BASE + eave, (96, 97, 94))
    else:
        _pitch(
            m,
            sh.orient_polygons(p),
            np.array(recipe["axis"]),
            recipe["offset"],
            recipe["half"],
            eave,
            recipe["rise"],
            (81, 74, 72),
            color,
        )
    scene = m.scene()
    for mesh in scene.geometry.values():
        mesh.vertices = mesh.vertices.astype("float32")
        mesh.update_faces(mesh.area_faces > 1e-9)
        mesh.remove_unreferenced_vertices()
    return scene


def propose(scene, row, p, tags, raster):
    if (
        row["model"]
        not in {
            "Generic",
            "Quay apartments",
            "Street study",
            "Mapped block",
            "Service study",
        }
        or row["source"] != "DSM-DTM p90"
    ):
        return {
            "state": "preserve",
            "reason": "Specialised model or manually estimated height",
        }
    if (
        p.geom_type != "Polygon"
        or p.interiors
        or p.area / p.minimum_rotated_rectangle.area < 0.7
    ):
        return {"state": "defer", "reason": "Complex outline"}
    x, y, z = cells(p, raster)
    # Hold out complete 4 m blocks. The published baseline may have used these
    # cells. This is a screening test, not independent ground truth.
    test = ((np.floor(x / 4) + np.floor(y / 4)) % 2) == 0
    train = ~test
    if test.sum() < 20 or train.sum() < 20 or np.percentile(z[train], 10) < 2.6:
        return {"state": "defer", "reason": "Sparse data or mixed ground returns"}
    recipe = fit(p, x[train], y[train], z[train])
    alternative = candidate(p, recipe, tags)
    sample = x[test], y[test], z[test]
    old = roof_check(scene, row["faces"], sample, BASE)
    new = roof_check(
        alternative,
        {k: (0, len(m.faces)) for k, m in alternative.geometry.items()},
        sample,
        BASE,
    )
    improved = (
        old["hits"] == new["hits"] == len(sample[0])
        and old["median"] - new["median"] >= 0.5
        and new["large"] <= old["large"]
    )
    result = {
        "state": "review" if improved else "reject",
        "recipe": recipe,
        "baseline": old,
        "candidate": new,
    }
    if improved:
        result["mesh"] = alternative
    return result
