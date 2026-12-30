"""Illustrative infill planting along the marina approach. ENU metres."""

import json
from collections import Counter
from pathlib import Path

import drive_ground as dg
import numpy as np
import shapely as sh
from autumn_litter import trees
from realm_layout import frame
from realm_views import heights
from scipy.spatial import cKDTree
from shapely.affinity import translate

OUT = Path("runs/autumn")
BASE = Path("unreal/CityForge/Content/CityForge/SurveyFronts01")


def main():
    rng = np.random.default_rng(125119)

    def read(p):
        return json.loads(p.read_bytes())

    ground = heights()
    data = (BASE / "ground.bin").read_bytes()
    cells = (
        np.frombuffer(data, "u1", count=int(np.prod(dg.SHAPE))).reshape(dg.SHAPE).copy()
    )
    region = sh.box(-478, -240, 218, 246)
    walls, paths, roads = [], [], []
    for f in read(dg.MAP)["features"]:
        g = translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        if not g.intersects(region.buffer(30)):
            continue
        t = f["properties"]
        if "building" in t or t.get("natural") == "water":
            walls.append(g)
        if g.geom_type != "LineString":
            continue
        h = t.get("highway")
        if h in {"footway", "cycleway", "path", "steps", "pedestrian"}:
            paths.append(g)
        if h in dg.MOTOR and "tunnel" not in t and "bridge" not in t:
            roads.append((g, t.get("name"), f["id"]))
    lanes = sh.STRtree([g for g, _, _ in roads])
    walls, paths = sh.STRtree(walls), sh.STRtree(paths)
    old = cKDTree([v[:2] for v in trees()])
    layout = read(Path("runs/realm/layout.json"))
    previous = read(Path("unreal/CityForge/Saved/StreetInputs/layout.json"))
    lamps = cKDTree(
        [
            v[:2]
            for group in (previous, layout)
            for k, vs in group.items()
            if "Lamp" in k
            for v in vs
        ]
    )
    # Include the three omitted street trees in the exclusion zone.
    keep = [layout["Tree3"][i][:2] for i in (0, 12, 14)]
    keep.extend(p["eye"][:2] for p in read(OUT / "poses.json") if p["eye"][2] < 15)
    cameras = cKDTree(keep)
    points = []
    for j, (line, name, ident) in enumerate(roads):
        if name not in {"Canute Road", "Ocean Way", "Channel Way", "Albert Road South"}:
            continue
        for sign in (-1, 1):
            last = -20
            for d in np.arange(4 + 2 * sign, line.length - 2, 1.25):
                if d - last < 10.5:
                    continue
                q, _, side = frame(line, d)
                xy = q + sign * side * 5.06
                point = sh.Point(xy)
                if not region.contains(point):
                    continue
                # Preserve the sightline to the curved corner and shop fronts
                # from the photographed junction on Canute Road.
                if -307 < xy[0] < -292 and 173 < xy[1] < 180:
                    continue
                if (
                    old.query(xy)[0] < 7.7
                    or lamps.query(xy)[0] < 3.1
                    or cameras.query(xy)[0] < 4
                ):
                    continue
                if any(np.linalg.norm(xy - v["pose"][:2]) < 8.3 for v in points):
                    continue
                if any(
                    i != j
                    for i in lanes.query(point, predicate="dwithin", distance=6.3)
                ):
                    continue
                if len(walls.query(point, predicate="dwithin", distance=3.35)) or len(
                    paths.query(point, predicate="dwithin", distance=0.86)
                ):
                    continue
                x, y = xy
                i, jj = int((x - dg.WEST) * 2), int((dg.NORTH - y) * 2)
                if cells[jj - 1 : jj + 2, i - 1 : i + 2].any():
                    continue
                z = ground(xy + np.array([[0.6, 0], [0, 0.6], [-0.6, 0], [0, -0.6]]))
                if np.ptp(z) > 0.145:
                    continue
                size = rng.uniform(0.91, 1.13)
                pose = [
                    x,
                    y,
                    ground(xy) - 0.035,
                    rng.uniform(-180, 180),
                    size,
                    size * rng.uniform(1.31, 1.59),
                ]
                points.append(
                    {
                        "pose": np.round(pose, 5).tolist(),
                        "tree": int(rng.integers(4)),
                        "source": ident,
                        "street": name,
                    }
                )
                dg.stamp(cells, point.buffer(0.54), dg.SOLID)
                last = d
    (OUT / "avenue.json").write_text(json.dumps(points, indent=2))
    (OUT / "ground.bin").write_bytes(cells.tobytes() + data[cells.size :])
    print(Counter(p["street"] for p in points))


if __name__ == "__main__":
    main()
