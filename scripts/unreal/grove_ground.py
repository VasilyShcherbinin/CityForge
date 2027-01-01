"""Reserve the 12 new trunks without changing terrain or road tags."""

import json
from pathlib import Path

import numpy as np
import shapely as sh

if __package__:
    from . import drive_ground as drive
else:
    import drive_ground as drive


def updated(data, sites):
    count = int(np.prod(drive.SHAPE))
    grid = np.frombuffer(data, dtype="u1", count=count).reshape(drive.SHAPE).copy()
    if len(sites) != 12:
        raise ValueError("Square layout")
    # Only touch the grid once per cell. A distinct ID also catches
    # any site that falls outside the grid or is completely obscured.
    occupied = np.zeros_like(grid)
    for i, (_, x, y, *_) in enumerate(sites, start=1):
        drive.stamp(occupied, sh.Point(x, y).buffer(0.48), i)
    cells = np.flatnonzero(occupied)
    if len(np.unique(occupied.flat[cells])) != len(sites) or grid.flat[cells].any():
        raise ValueError("Tree pits must occupy open cells")
    grid.flat[cells] = drive.SOLID
    return grid.tobytes() + data[count:]


if __name__ == "__main__":
    parent = Path("unreal/CityForge/Content/CityForge/SurveyPortrait02/ground.bin")
    sites = json.loads((drive.SAVED / "Grove/sites.json").read_bytes())
    Path("runs/grove/ground.bin").write_bytes(updated(parent.read_bytes(), sites))
