"""Stamp only the new approach objects, leaving every road cell intact."""

from pathlib import Path

import drive_ground as drive
import numpy as np
from station_forecourt import obstacles

PARENT = Path("unreal/CityForge/Content/CityForge/SurveyStation04/ground.bin")


def update(data):
    count = int(np.prod(drive.SHAPE))
    grid = np.frombuffer(data, dtype="u1", count=count).reshape(drive.SHAPE).copy()
    occupancy = np.zeros_like(grid)
    for polygon in obstacles():
        drive.stamp(occupancy, polygon, 1)
    touched = occupancy == 1
    if (grid[touched] > drive.SOLID).any() or not 100 <= int(
        (grid[touched] == 0).sum()
    ) <= 300:
        raise ValueError("Check the forecourt against the road network")
    grid[touched] = drive.SOLID
    return grid.tobytes() + data[count:]


if __name__ == "__main__":
    (drive.SAVED / "Station/ground.bin").write_bytes(update(PARENT.read_bytes()))
