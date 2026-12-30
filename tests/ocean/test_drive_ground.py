"""Driving field axis, collision priority and binary contract."""

import struct

import numpy as np
import shapely as sh

from scripts.unreal.drive_ground import ELEVATION, SHAPE, add_props, classify, write


def test_crossing_and_solids():
    # Coordinates are cell-centred on a 32 metre square in the northwest.
    def point(col, row):
        return -2239.75 + col / 2, 1599.75 - row / 2

    def line(*pairs):
        return sh.LineString([point(*p) for p in pairs])

    def block(col, row):
        return sh.box(*point(col - 3, row + 3), *point(col + 3, row - 3))

    features = {
        "lot": (block(8, 6), {"amenity": "parking"}),
        "street": (line((0, 30), (16, 30), (63, 30)), {"highway": "residential"}),
        "rail": (line((16, 0), (16, 30), (16, 63)), {"railway": "rail"}),
        "other": (line((50, 0), (50, 63)), {"railway": "rail"}),
        "wall": (line((32, 0), (32, 63)), {"barrier": "city_wall"}),
        "building": (block(5, 30), {"building": "yes"}),
        "bridge": (line((25, 55), (40, 55)), {"highway": "service", "bridge": "yes"}),
    }
    grid = classify(features, block(40, 30), (64, 64))
    assert grid.dtype == np.uint8
    assert grid[6, 8] == 3 and grid[8, 6] == 3
    assert grid[6, 16] == 1 and grid[16, 6] == 0
    assert grid[30, 16] == 2 and grid[30, 50] == 1
    assert grid[30, 32] == grid[30, 5] == grid[30, 40] == grid[55, 26] == 1


def test_raw_order(tmp_path):
    path = tmp_path / "ground.bin"
    cells = np.zeros(SHAPE, dtype="u1")
    cells[1, 2] = 3
    elevation = np.zeros(ELEVATION)
    elevation[2, 3] = 17.25
    write(path, cells, elevation)
    assert path.stat().st_size == 28792116
    with path.open("rb") as source:
        source.seek(6880 + 2)
        assert source.read(1) == b"\x03"
        source.seek(6880 * 4120 + (2 * 431 + 3) * 4)
        assert struct.unpack("<f", source.read(4))[0] == 17.25


def test_drive_only_instances_and_boundary():
    cells = np.zeros((64, 64), dtype=np.uint8)
    cells[55] = 2

    def pose(col, row):
        return [-2239.75 + col / 2, 1599.75 - row / 2, 0, 90, 0, 0, 1]

    boundary = np.zeros((10, 3, 3))
    a, b, c, d = [
        pose(col, row)[:3] for col, row in [(8, 52), (9, 52), (9, 58), (8, 58)]
    ]
    boundary[0] = [a, b, c]
    boundary[1] = [a, c, d]
    add_props(
        cells,
        {"Car1": [pose(10, 10)]},
        {"Tree2": [pose(20, 10)]},
        {
            "Tree1": [pose(30, 10)],
            "Car1": [pose(40, 10)],
            "Lamp": [pose(50, 10)],
            "Person6": [pose(60, 10)],
        },
        boundary,
    )
    assert cells[14, 10] == 1 and cells[10, 14] == 0
    assert cells[10, 20] == cells[10, 50] == cells[10, 60] == 1
    assert cells[10, 30] == cells[10, 40] == 0
    assert cells[54, 8] == cells[56, 8] == 1
    assert cells[55, 8] == 2
