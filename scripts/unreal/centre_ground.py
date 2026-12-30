"""Limit changes to the bridge, loading drive, retail entrance and new Guildhall steps."""

import json
from pathlib import Path

import drive_ground as drive
import numpy as np
import shapely as sh
from shapely.affinity import translate


def build():
    source = Path("unreal/CityForge/Content/CityForge")
    original = (source / "SurveyAreas03/ground.bin").read_bytes()
    count = int(np.prod(drive.SHAPE))
    grid = np.frombuffer(original, dtype="u1", count=count).reshape(drive.SHAPE).copy()
    features = {
        f["id"]: (
            translate(sh.geometry.shape(f["geometry"]), -442960, -110840),
            f["properties"],
        )
        for f in json.loads(drive.MAP.read_bytes())["features"]
    }
    link, _ = features.pop("way/250766284")
    loading, _ = features.pop("way/146617573")
    water = sh.union_all(
        [g for g, t in features.values() if t.get("natural") == "water"]
    ).intersection(drive.FRAME)
    revised = drive.classify(features, water)
    with np.load(drive.SAVED / "Urban/boundary.npz") as mesh:
        beams = mesh["tri"].reshape(-1, 10, 3, 3)
        offset = beams.mean(axis=(1, 2))[:, :2] - [-1301.247, 1055.206]
        distance = offset @ [-0.837, -0.547]
        across = offset @ [0.547, -0.837]
        gate = (abs(across) < 3.2) & (distance > 6) & (distance < 10)
        if np.flatnonzero(gate).tolist() != [7, 8, 9, 1009, 1010, 1011]:
            raise ValueError("Retail entrance has changed")
        np.save("runs/centre/entrance.npy", gate.repeat(10))
        drive.add_props(
            revised,
            *(
                json.loads((drive.SAVED / f).read_bytes())
                for f in [
                    "Parking/cars.json",
                    "Urban/trees.json",
                    "StreetInputs/layout.json",
                ]
            ),
            beams[~gate].reshape(-1, 3, 3),
        )
    region = np.zeros_like(grid)
    drive.stamp(region, link, 1)
    # Only release the underpass between the two masonry piers.
    y, x = np.nonzero(region)
    a = (x + 0.5) / 2 - 2240 + 1251.75
    b = 1600 - (y + 0.5) / 2 - 837.91
    mid = abs((a * 29.4 + b * 20.3) / np.hypot(29.4, 20.3)) < 15
    update = mid & (grid[y, x] == drive.SOLID) & (revised[y, x] != drive.SOLID)
    grid[y[update], x[update]] = revised[y[update], x[update]]
    roads = int((revised[y[update], x[update]] == drive.ROAD).sum())
    if roads < 20:
        raise ValueError("Check Westquay road " + str(roads))
    print(int(update.sum()), "cells reopened,", roads, "road cells")
    region.fill(0)
    drive.stamp(region, loading, 1)
    y, x = np.nonzero(region)
    across = (x / 2 + 0.25 - 2240 + 909.235) * (-0.079) + (
        1600 - y / 2 - 0.25 - 1021.465
    ) * 0.997
    open_drive = (
        (np.abs(across) < 2.24)
        & (grid[y, x] == drive.SOLID)
        & (revised[y, x] != drive.SOLID)
    )
    grid[y[open_drive], x[open_drive]] = revised[y[open_drive], x[open_drive]]
    print(int(open_drive.sum()), "Vincents Walk cells reopened")
    region.fill(0)
    for beam in beams[gate]:
        drive.stamp(
            region,
            sh.Polygon([*beam[0, :, :2], beam[1, 2, :2]]).buffer(0.354, quad_segs=3),
            1,
        )
    y, x = np.nonzero(region)
    grid[y, x] = revised[y, x]
    region.fill(0)
    drive.stamp(region, sh.box(-1096.4, 1373.8, -1089.4, 1399.34), 1)
    if np.any((region == 1) & (grid == drive.ROAD)):
        raise ValueError("Steps encroach on road")
    grid[region == 1] = drive.SOLID
    Path("runs/centre/ground.bin").write_bytes(grid.tobytes() + original[count:])


if __name__ == "__main__":
    build()
