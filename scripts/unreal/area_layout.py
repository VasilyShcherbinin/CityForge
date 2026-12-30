"""Enrich named approaches with street trees, people and furniture, by district."""

import json
from collections import Counter, defaultdict
from pathlib import Path

import drive_ground as dg
import numpy as np
import shapely as sh
from area_views import AREAS, BASE, OUT, area, roads
from realm_layout import frame
from realm_views import heights
from scipy.spatial import cKDTree
from shapely.affinity import translate


def read(path):
    return json.loads(Path(path).read_bytes())


def main():
    parent = Path("unreal/CityForge/Content/CityForge") / BASE
    data = (parent / "ground.bin").read_bytes()
    cells = (
        np.frombuffer(data, "u1", count=int(np.prod(dg.SHAPE))).reshape(dg.SHAPE).copy()
    )
    old = cells.copy()
    ground = heights()
    trees = cKDTree(
        [
            p[:2]
            for k, vs in read("runs/autumn/SurveyAutumn03/trees.json").items()
            if "bark" in k
            for p in vs
        ]
    )
    lamps = cKDTree(
        [
            p[:2]
            for group in (
                "unreal/CityForge/Saved/StreetInputs/layout.json",
                "runs/realm/layout.json",
            )
            for k, vs in read(group).items()
            if "Lamp" in k
            for p in vs
        ]
    )
    eyes = cKDTree(
        [
            v["eye"][:2]
            for v in read(OUT / "poses.json") + read("runs/autumn/poses.json")
        ]
    )
    walls = []
    paths = []
    for f in read(dg.MAP)["features"]:
        t = f["properties"]
        if (
            t.get("building")
            or t.get("natural") == "water"
            or t.get("railway")
            or t.get("bridge")
        ):
            walls.append(translate(sh.geometry.shape(f["geometry"]), -442960, -110840))
        if t.get("highway") in ("path", "footway", "cycleway", "pedestrian", "steps"):
            paths.append(translate(sh.geometry.shape(f["geometry"]), -442960, -110840))
    walls, paths = sh.STRtree(walls), sh.STRtree(paths)
    lanes = roads()
    road_tree = sh.STRtree([g for g, _, _ in lanes])
    radius = {
        "Tree": 0.54,
        "Planter": 1.12,
        "Bin": 0.44,
        "Rack": 0.65,
        "Person": 0.4,
        "Bench": 1.2,
    }
    fresh = defaultdict(list)
    layout = defaultdict(list)
    meta = []
    for num, district in enumerate(AREAS):
        if district == "Marina":
            continue
        rng = np.random.default_rng(341705 + num)
        counts = Counter()
        for j, (line, t, key) in enumerate(lanes):
            if not t.get("name") or t["highway"] in {
                "service",
                "trunk",
                "trunk_link",
                "primary_link",
            }:
                continue
            ped = t["highway"] == "pedestrian"
            mainroad = t["highway"] not in {
                "residential",
                "living_street",
                "unclassified",
            }
            for sign in (-1, 1):
                for d in np.arange(5.8 + sign * 1.4, line.length - 3.5, 6.15):
                    q, f, side = frame(line, d)
                    p = q + side * sign * (2.86 if ped else 5.01)
                    x, y = p
                    if not (
                        -2235 < x < 1195 and -455 < y < 1595 and area(x, y) == district
                    ):
                        continue
                    if -480 < x < 222 and -267 < y < 250:
                        continue
                    if eyes.query(p)[0] < 4.4:
                        continue
                    point = sh.Point(p)
                    if any(
                        i != j and lanes[i][1]["highway"] != "pedestrian"
                        for i in road_tree.query(
                            point, predicate="dwithin", distance=5.25
                        )
                    ):
                        continue
                    u, v = int(2 * (x - dg.WEST)), int(2 * (dg.NORTH - y))
                    if cells[v - 1 : v + 2, u - 1 : u + 2].any():
                        continue
                    yaw = np.degrees(np.arctan2(f[1], f[0]))
                    bn = int(x // 10), int(y // 10)
                    neighbour = [
                        a
                        for i in range(bn[0] - 1, bn[0] + 2)
                        for b in range(bn[1] - 1, bn[1] + 2)
                        for a in fresh[i, b]
                    ]
                    z = ground(p)
                    chance = rng.random()
                    if chance < (0.49 if mainroad else 0.38):
                        role = "Tree"
                        if (
                            trees.query(p)[0] < 8
                            or lamps.query(p)[0] < 3.2
                            or any(np.linalg.norm(p - a) < 9.8 for a in neighbour)
                        ):
                            continue
                        if len(walls.query(point, predicate="dwithin", distance=3.28)):
                            continue
                    elif chance < (0.73 if mainroad else 0.52):
                        role = "Person"
                    elif chance < (0.925 if mainroad else 0.61):
                        role = rng.choice(
                            ["Planter", "Bin", "Rack", "Bench"],
                            p=[0.4, 0.29, 0.14, 0.17],
                        )
                    else:
                        continue
                    r = radius[role]
                    if len(walls.query(point, predicate="dwithin", distance=r + 0.4)):
                        continue
                    if role != "Person" and len(
                        paths.query(point, predicate="dwithin", distance=r + 0.27)
                    ):
                        continue
                    if r > 0.7 and cells[v - 3 : v + 4, u - 3 : u + 4].any():
                        continue
                    if np.ptp(
                        ground(p + np.array([[r, 0], [0, r], [-r, 0], [0, -r]]))
                    ) > (0.15 if role == "Tree" else 0.095):
                        continue
                    label = str(role)
                    scale = height = 1.0
                    lift = 0.028
                    if role == "Tree":
                        fresh[bn].append(p)
                        label += str(rng.integers(4))
                        yaw = rng.uniform(-180, 180)
                        scale = rng.uniform(0.86, 1.12)
                        height = scale * rng.uniform(1.19, 1.53)
                        lift = -0.033
                    elif role == "Person":
                        label += str(rng.integers(10))
                        yaw += rng.choice([0, 180]) + rng.uniform(-12, 12)
                        scale = height = rng.uniform(0.92, 1.07)
                    else:
                        yaw -= sign * 90
                    pose = np.round(
                        [x, y, z + lift, yaw, 0, 0, scale, height], 5
                    ).tolist()
                    layout[label].append(pose)
                    dg.stamp(cells, sh.Point(pose[:2]).buffer(r), dg.SOLID)
                    meta.append([district, role, key, t["name"], *pose[:2], r])
                    counts[role] += 1
        print(district, counts, flush=True)
    if np.any((old != cells) & (old != 0)):
        raise ValueError("Obstacle conflict")
    (OUT / "layout.json").write_text(json.dumps(layout))
    (OUT / "placements.json").write_text(json.dumps(meta))
    (OUT / "ground.bin").write_bytes(cells.tobytes() + data[cells.size :])


if __name__ == "__main__":
    main()
