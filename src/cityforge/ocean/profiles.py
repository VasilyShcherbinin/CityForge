"""Per-building comparison against pinned EA surface minus terrain cells."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.affinity import translate

from .district import BASE, ROOT
from .review import roof_check

DATA = ROOT / "osm"


def samples(p, grid):
    inner = p.buffer(-1.5)
    if inner.area < 8:
        inner = p.buffer(-0.35)
    if inner.is_empty:
        inner = p
    x, y, X, Y = inner.bounds
    r, c = np.mgrid[
        max(0, int(1599 - Y)) : max(0, min(2060, int(1601 - y))),
        max(0, int(x + 2239)) : max(0, min(3440, int(X + 2241))),
    ]
    mask = sh.contains_xy(inner, c - 2239.5, 1599.5 - r) & (grid[r, c] != -32768)
    return c[mask] - 2239.5, 1599.5 - r[mask], grid[r[mask], c[mask]] * 0.01


def baseline(folder):
    import trimesh

    model = folder / "model.glb"
    report = json.loads((folder / "report.json").read_text())
    assert sha256(model.read_bytes()).hexdigest() == report["glb_sha256"]
    scene = trimesh.load_scene(model, process=False)
    grid = np.load(DATA / "profiles.npz")["heights"]
    shapes = {
        f["id"]: translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        for f in json.loads((DATA / "itchen.geojson").read_text())["features"]
        if f["properties"].get("building")
    }
    fits = {
        row["id"]: roof_check(
            scene, row["faces"], samples(shapes[row["id"]], grid), BASE
        )
        for row in report["extension"]
    }
    (DATA / "prior-fit.json").write_text(
        json.dumps(
            {"baseline": report["glb_sha256"], "fits": fits}, sort_keys=True, indent=1
        )
        + "\n"
    )


if __name__ == "__main__":
    import sys

    baseline(Path(sys.argv[1]))
