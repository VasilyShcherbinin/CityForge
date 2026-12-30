"""Compare the highest roof hit per one-metre LiDAR cell before and after the study."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from union_castle import ORIGIN, build


def check(path):
    report = json.loads((path / "report.json").read_text(encoding="utf8"))
    row = next(r for r in report["extension"] if r["id"] == "way/184359502")
    footprint = sh.Polygon(row["outline"][0])
    study = Path("studies/ocean-village")
    h = np.load(study / "osm/profiles.npz")["heights"].astype(float)
    dtm = np.load(study / "elevation/terrain.npz")["cm"]
    i, j = np.mgrid[1444:1470, 1728:1770]
    x, y = j - 2239.5, 1599.5 - i
    mask = sh.contains_xy(footprint, x, y) & (h[i, j] != -32768)
    xy = np.column_stack([x[mask], y[mask]])
    expected = (h[i, j] + dtm[i, j])[mask] / 100
    hit = np.full(len(xy), -np.inf)
    model = build()
    for parts in model.parts.values():
        tri = (
            np.array([p for p, c in parts])
            @ np.array([[0.99994, -0.0109, 0], [0.0109, 0.99994, 0], [0, 0, 1]])
            + ORIGIN
        )
        for a, b, c in tri:
            matrix = np.stack([(b - a)[:2], (c - a)[:2]])
            if abs(np.linalg.det(matrix)) < 1e-8:
                continue
            u, v = ((xy - a[:2]) @ np.linalg.inv(matrix)).T
            take = (u >= 0) & (v >= 0) & (u + v <= 1)
            height = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
            hit[take] = np.maximum(hit[take], height[take])
    for tag, roof in [
        ("release", np.full_like(hit, row["ground"] + row["height"])),
        ("revised", hit),
    ]:
        err = np.abs(roof - expected)[np.isfinite(roof)]
        print(
            tag,
            len(err),
            "/",
            len(xy),
            "median",
            np.median(err),
            "mean",
            np.mean(err),
            "over 3 m",
            np.count_nonzero(err > 3.0),
        )


if __name__ == "__main__":
    check(Path(sys.argv[1]))
