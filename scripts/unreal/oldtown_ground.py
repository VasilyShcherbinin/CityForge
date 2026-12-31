"""Add obstacles to the existing drive grid without moving any traffic surfaces."""

import json
from pathlib import Path

import drive_ground as drive
import numpy as np
import shapely as sh


def update(data, points):
    count = int(np.prod(drive.SHAPE))
    grid = np.frombuffer(data, dtype="u1", count=count).reshape(drive.SHAPE).copy()
    layer = np.zeros_like(grid)
    for x, y, r in points:
        drive.stamp(layer, sh.Point(x, y).buffer(r), 1)
    if (grid[layer == 1] > drive.SOLID).any():
        raise ValueError("Obstacle in road")
    grid[layer == 1] = drive.SOLID
    return grid.tobytes() + data[count:]


if __name__ == "__main__":
    src = Path("unreal/CityForge/Content/CityForge/SurveyParade01/ground.bin")
    details = json.loads(Path("studies/old-town/landmarks.json").read_bytes())
    points = [(*p, 0.32) for e in details.values() for p in e.get("bollards", [])]
    points.extend(
        json.loads((drive.SAVED / "OldTown/square.json").read_bytes())["obstacles"]
    )
    (drive.SAVED / "OldTown/ground.bin").write_bytes(update(src.read_bytes(), points))
