"""Stamp the isolated street props without changing terrain or road cells."""

import json
from pathlib import Path

import drive_ground as drive
import numpy as np
import shapely as sh


def main():
    data = Path(
        "unreal/CityForge/Content/CityForge/SurveyCentre10/ground.bin"
    ).read_bytes()
    count = int(np.prod(drive.SHAPE))
    grid = np.frombuffer(data, dtype="u1", count=count).reshape(drive.SHAPE).copy()
    occupancy = np.zeros_like(grid)
    obstacles = json.loads((drive.SAVED / "Benchmark/obstacles.json").read_bytes())
    for polygon in obstacles:
        drive.stamp(occupancy, sh.from_geojson(polygon), 1)
    if not occupancy.any() or grid[occupancy == 1].any():
        raise ValueError("Check benchmark prop footprints")
    grid[occupancy == 1] = drive.SOLID
    Path("runs/benchmark/ground.bin").write_bytes(grid.tobytes() + data[count:])
    print(len(obstacles), "obstacles,", occupancy.sum(), "cells")


if __name__ == "__main__":
    main()
