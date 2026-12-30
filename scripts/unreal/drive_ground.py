"""Build the driving pawn's single-surface lookup from the v2 study.

Raw C-order, north first. 4120 x 6880 uint8 half-metre cells followed by
259 x 431 little-endian float32 elevation vertices in metres ODN. The grid
origin is (-2240, 1600) in ENU. In Unreal use (X / 100, -Y / 100).
"""

import json
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.affinity import translate

from cityforge.ocean.itchen import DECK, FRAME, MAP
from cityforge.ocean.terrain import NORTH, WEST, Terrain

SAVED = Path("unreal/CityForge/Saved")
OUT = SAVED / "DriveGround/ground.bin"
SHAPE = (4120, 6880)
ELEVATION = (259, 431)
SOLID, ROAD, PARKING = 1, 2, 3
RAMPS = {
    "way/" + key
    for key in (
        "154260056",
        "262289410",
        "865392363",
        "865392362",
        "127678562",
        "865392361",
        "9660165",
        "300713852",
        "979561312",
    )
}
MOTOR = {
    "residential",
    "service",
    "living_street",
    "unclassified",
    "trunk",
    "primary",
    "primary_link",
    "secondary",
    "tertiary",
    "tertiary_link",
}


def stamp(grid, shape, code):
    """Sample cell centres inside the clipped extent, preserving polygon holes."""
    if shape.is_empty:
        return
    w, s, e, n = shape.bounds
    x0, y0 = max(0, int(2 * (w - WEST))), max(0, int(2 * (NORTH - n)))
    x1 = min(grid.shape[1], int(2 * (e - WEST)) + 1)
    y1 = min(grid.shape[0], int(2 * (NORTH - s)) + 1)
    if x0 >= x1 or y0 >= y1:
        return
    x = WEST + np.arange(x0, x1) * 0.5 + 0.25
    y = NORTH - np.arange(y0, y1) * 0.5 - 0.25
    sh.prepare(shape)
    cells = grid[y0:y1, x0:x1]
    hit = sh.intersects_xy(shape, x, y[:, None])
    cells[hit] = code


def classify(features, water, size=SHAPE):
    cells = np.zeros(size, dtype=np.uint8)
    roads, rails, blocks = [], [], []
    street_nodes, rail_nodes = set(), set()
    for key, (g, t) in features.items():
        if t.get("tunnel") == "yes":
            continue
        if key == DECK or key in RAMPS:
            # The terrain grid cannot represent the elevated Itchen Bridge.
            blocks.append(g.buffer(8))
        elif t.get("building"):
            blocks.append(g)
        elif t.get("barrier") == "city_wall":
            blocks.append(g.buffer(1.3))
        elif t.get("railway") == "rail":
            rails.append(g.buffer(1.75))
            if not t.get("bridge"):
                rail_nodes.update(g.coords)
        elif t.get("highway") in MOTOR:
            radius = 2.25 if t["highway"] == "service" else 3.55
            surface = g if isinstance(g, sh.Polygon) else g.buffer(radius, quad_segs=3)
            if t.get("bridge"):
                blocks.append(surface)
            else:
                roads.append(surface)
                if isinstance(g, sh.LineString):
                    street_nodes.update(g.coords)
        elif t.get("amenity") == "parking" and isinstance(g, sh.Polygon):
            stamp(cells, g, PARKING)
    for g in roads:
        stamp(cells, g, ROAD)
    # Allow a road through the rail bed only at a shared level-crossing vertex.
    crossings = np.zeros_like(cells)
    for point in street_nodes & rail_nodes:
        stamp(crossings, sh.Point(point).buffer(7), 1)
    crossings[cells != ROAD] = 0
    for g in rails:
        stamp(cells, g, SOLID)
    cells[crossings != 0] = ROAD
    for g in blocks:
        stamp(cells, g, SOLID)
    stamp(cells, water, SOLID)
    return cells


def add_props(cells, parked, trees, street, boundary):
    """Use the Drive level's static instances only. Street traffic is removed."""
    # urban_layout.beams writes two top and eight side triangles per segment.
    # Reuse these clipped outlines so gates and access paths remain open.
    # Give narrow fences a margin of half the grid diagonal to avoid gaps.
    beams = boundary.reshape(-1, 10, 3, 3)
    if not np.array_equal(beams[:, 0, [0, 2]], beams[:, 1, [0, 1]]):
        raise ValueError("Unexpected urban boundary topology")
    outlines = np.concatenate([beams[:, 0], beams[:, 1, 2:3]], axis=1)
    margins = sh.buffer(sh.polygons(outlines[:, :, :2]), 0.354, quad_segs=3)
    roads = cells == ROAD
    for polygon in margins:
        stamp(cells, polygon, SOLID)
    cells[roads] = ROAD

    for group, poses in parked.items():
        # Approximate the three body shapes and their wing mirrors.
        length = (4.14, 4.79, 4.56)[int(group.removeprefix("Car")) % 3]
        for x, y, _, yaw, _, _, scale in poses:
            angle = np.radians(yaw)
            axis = np.array([np.cos(angle), np.sin(angle)])
            nose = axis * (length / 2 * scale + 0.10)
            side = np.array([-axis[1], axis[0]]) * (1.13 * scale + 0.10)
            p = np.array([x, y])
            box = sh.Polygon(
                [p - nose - side, p + nose - side, p + nose + side, p - nose + side]
            )
            stamp(cells, box, SOLID)
    for groups, keys in ((trees, ("Tree",)), (street, ("Lamp", "Person"))):
        for group, poses in groups.items():
            if group.startswith(keys):
                for x, y, _, _, _, _, scale in poses:
                    radius = max(0.40, 0.42 * scale)
                    stamp(cells, sh.Point(x, y).buffer(radius, quad_segs=4), SOLID)


def write(path, cells, grid):
    if cells.shape != SHAPE or grid.shape != ELEVATION or not np.isfinite(grid).all():
        raise ValueError("Unexpected v2 terrain dimensions or invalid heights")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        cells.astype("u1", copy=False).tofile(f)
        grid.astype("<f4", copy=False).tofile(f)


def main():
    features = {
        f["id"]: (
            translate(sh.geometry.shape(f["geometry"]), -442960, -110840),
            f["properties"],
        )
        for f in json.loads(MAP.read_text(encoding="utf8"))["features"]
    }
    water = sh.union_all(
        [g for g, t in features.values() if t.get("natural") == "water"]
    ).intersection(FRAME)
    ground = Terrain(water, features["way/497396512"][0])
    cells = classify(features, water)
    with np.load(SAVED / "Urban/boundary.npz") as mesh:
        add_props(
            cells,
            json.loads((SAVED / "Parking/cars.json").read_text()),
            json.loads((SAVED / "Urban/trees.json").read_text()),
            json.loads((SAVED / "StreetInputs/layout.json").read_text()),
            mesh["tri"],
        )
    write(OUT, cells, ground.grid)
    print(OUT, OUT.stat().st_size, cells.shape, ground.grid.shape)
    print("Clear, solid, road, parking", np.bincount(cells.ravel()))


if __name__ == "__main__":
    main()
