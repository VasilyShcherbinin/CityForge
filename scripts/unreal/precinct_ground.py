"""Open the surveyed stretch below the mall and protect the new plaza obstacles."""

import json
from pathlib import Path

import drive_ground as drive
import numpy as np
import shapely as sh


def update(data, obstacles):
    count = int(np.prod(drive.SHAPE))
    grid = np.frombuffer(data, dtype="u1", count=count).reshape(drive.SHAPE).copy()
    region = np.zeros_like(grid)
    for obstacle in obstacles:
        g = sh.from_geojson(obstacle)
        if not g.is_valid or not sh.box(-1330, 650, -900, 1450).contains(g):
            raise ValueError(g.bounds)
        drive.stamp(region, g, 1)
    cells = np.flatnonzero(region)
    if not len(cells) or (grid.flat[cells] > 1).any():
        raise ValueError("Check paths and road clearances")
    print("Plaza cells", int((grid.flat[cells] == 0).sum()))
    grid.flat[cells] = drive.SOLID
    region.fill(0)
    # The OSM road runs under the retained roof. Only clear cells inside C103.
    axis = sh.LineString([(-1083.14, 887.7), (-1091.35, 938.97)])
    drive.stamp(region, axis.buffer(3.55), drive.ROAD)
    mask = np.zeros_like(grid)
    feature = next(
        f
        for f in json.loads(drive.MAP.read_bytes())["features"]
        if f["id"] == "way/250756944"
    )
    from shapely.affinity import translate

    drive.stamp(
        mask, translate(sh.geometry.shape(feature["geometry"]), -442960, -110840), 1
    )
    cells = np.flatnonzero(mask & (region == drive.ROAD))
    if len(cells) < 1350 or not (grid.flat[cells] == drive.SOLID).all():
        raise ValueError(("Underpass", len(cells)))
    grid.flat[cells] = drive.ROAD
    print("Underpass cells", len(cells))
    # Both lanes and the 8 m approaches must connect to the existing road.
    # The road bends west after the north portal. Follow the mapped ways
    # 1223172204, 997268068, 131388092 and 243994311 at quarter-metre intervals.
    path = sh.LineString(
        [
            (-1081.157, 874.180),
            (-1083.136, 887.698),
            (-1086.255, 906.467),
            (-1091.354, 938.966),
            (-1103.972, 997.983),
        ]
    )
    start = path.project(sh.Point(axis.coords[0]))
    stop = path.project(sh.Point(axis.coords[-1]))
    centres = sh.get_coordinates(
        sh.line_interpolate_point(path, np.arange(start - 8, stop + 8, 0.25))
    )
    along = np.gradient(centres, axis=0)
    across = along[:, ::-1] * [1, -1] / np.linalg.norm(along, axis=1)[:, None]
    points = (
        centres[:, None, :] + np.linspace(-3, 3, 25)[None, :, None] * across[:, None, :]
    )
    x, y = points.reshape(-1, 2).T
    road = grid[((1600 - y) * 2).astype(int), ((2240 + x) * 2).astype(int)]
    if not np.all(road == drive.ROAD):
        raise ValueError(("Disconnected lane", int((road != drive.ROAD).sum())))
    print("Lane samples", len(road))
    return grid.tobytes() + data[count:]


if __name__ == "__main__":
    data = Path(
        "unreal/CityForge/Content/CityForge/SurveyGrove04/ground.bin"
    ).read_bytes()
    shapes = json.loads((drive.SAVED / "Precinct/obstacles.json").read_bytes())
    Path("runs/precinct/ground.bin").write_bytes(update(data, shapes))
