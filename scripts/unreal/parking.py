"""Illustrative surface parking on v2 lots. Run with study Python, then bpy --export."""

import argparse
import json
from pathlib import Path

import numpy as np

SAVED = Path("unreal/CityForge/Saved")
OUT = (SAVED / "Parking").resolve()
WIDTH, DEPTH = 2.6, 5.0
HALF_AISLE = 3.0
PITCH = 2 * (HALF_AISLE + DEPTH) + 0.2
PAVEMENT = 0.015  # Car_Parks offset in centre.public_space


def rows(lot, free, access):
    """Fit the best paired rows, including space for a six metre driving aisle."""
    import shapely as sh

    rect = np.array(lot.minimum_rotated_rectangle.exterior.coords)
    origin = rect[:4].mean(axis=0)
    edges = np.diff(rect, axis=0)
    u = edges[np.argmax(np.linalg.norm(edges, axis=1))]
    u /= np.linalg.norm(u)
    best, count = [], 0
    for direction in (u, np.array([-u[1], u[0]])):
        side = np.array([-direction[1], direction[0]])
        basis = np.array([direction, side])
        a, b = np.max((rect - origin) @ basis.T, axis=0)
        n = int((2 * a - 0.3) / WIDTH)
        if n < 2 or b * 2 < DEPTH + 2 * HALF_AISLE:
            continue
        space, drive = [
            sh.transform(g, lambda xy, m=basis.T: (xy - origin) @ m)
            for g in (free, access)
        ]
        sh.prepare(space)
        sh.prepare(drive)
        # Shared cross-aisles break up long runs.
        x = (np.arange(n) - (n - 1) / 2) * WIDTH
        keep = np.ones(n, bool)
        if n > 18:
            keep = (np.arange(n) - n // 2 + 1) % 19 >= 3
        for phase in np.arange(0, PITCH, PITCH / 8):
            y = np.arange(-b + HALF_AISLE + 0.1 + phase, b, PITCH)[:, None]
            if not len(y):
                continue
            left, right = x - WIDTH / 2, x + WIDTH / 2
            clear = keep & sh.covers(
                drive, sh.box(left, y - HALF_AISLE, right, y + HALF_AISLE)
            )
            candidate = []
            for sign in (-1, 1):
                start = y + sign * HALF_AISLE
                bays = sh.box(left, start, right, start + sign * DEPTH)
                valid = clear & sh.covers(space, bays)
                for i, line in enumerate(valid):
                    breaks = np.flatnonzero(np.diff(np.r_[False, line, False]))
                    for first, end in breaks.reshape(-1, 2):
                        if end - first >= 2:
                            centre = origin + (start[i, 0] + sign * DEPTH / 2) * side
                            candidate.append(
                                (
                                    centre + x[first:end, None] * direction,
                                    direction,
                                    sign * side,
                                )
                            )
            score = sum(len(row[0]) for row in candidate)
            if score > count:
                best, count = candidate, score
    return best


def paint(centres, along, outward):
    """One stripe per shared boundary. End stripe closes the row at its far end."""

    def strip(mid, x, y):
        return [mid - x - y, mid + x - y, mid + x + y, mid - x + y]

    normal = np.array([-along[1], along[0]])
    half = WIDTH / 2
    for p in [*centres - half * along, centres[-1] + half * along]:
        yield strip(p - 0.05 * outward, along * 0.05, normal * (DEPTH / 2 - 0.05))
    end = (centres[0] + centres[-1]) / 2 + outward * (DEPTH / 2 - 0.05)
    yield strip(end, along * (len(centres) * half + 0.05), normal * 0.05)


def vehicle(p, forward, ground, variant):
    """Fit contact plane through the approximate four wheel positions."""
    side = np.array([-forward[1], forward[0]])
    half = (1.28, 1.415, 1.36)[variant % 3]
    z = ground(
        p
        + np.array([[-1], [1]])[:, None] * half * forward
        + np.array([[-1], [1]]) * 0.78 * side
    )
    slope = (z[1] - z[0]).mean() / (2 * half)
    cross = (z[:, 1] - z[:, 0]).mean() / 1.56
    if (
        abs(slope) > 0.10
        or abs(cross) > 0.08
        or abs(np.diff(z[1] - z[0]).item()) > 0.10
    ):
        return None
    yaw = np.degrees(np.arctan2(forward[1], forward[0]))
    pitch, roll = np.degrees(np.arctan([slope, cross]))
    return [*p, z.mean() + PAVEMENT, yaw, pitch, roll, 1.0]


def layout(*, inspect_bays=None):
    import shapely as sh
    from shapely.affinity import translate

    from cityforge.ocean.itchen import DECK, FRAME, MAP
    from cityforge.ocean.terrain import Terrain, cut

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
    obstacles, roads, lots = [], [], {}
    for key, (g, t) in features.items():
        if t.get("tunnel") == "yes":
            continue
        if key == DECK:
            obstacles.append(g.buffer(8))
        elif t.get("building"):
            obstacles.append(g.buffer(0.5))
        elif t.get("railway") == "rail" or t.get("barrier") == "city_wall":
            obstacles.append(g.buffer(2))
        elif "highway" in t:
            foot = t["highway"] in (
                "footway",
                "pedestrian",
                "steps",
                "cycleway",
                "path",
            )
            width = 1.1 if foot else 2.25 if t["highway"] == "service" else 3.55
            (obstacles if foot else roads).append(
                g if isinstance(g, sh.Polygon) else g.buffer(width, quad_segs=4)
            )
        elif t.get("amenity") == "parking" and isinstance(g, sh.Polygon):
            lots[key] = g.intersection(FRAME).difference(water)
    existing = json.loads((SAVED / "StreetInputs/layout.json").read_text())
    for group, transforms in existing.items():
        radius = 2.9 if group.startswith("Car") else 0.65
        obstacles.extend(
            sh.Point(p[:2]).buffer(radius, quad_segs=4) for p in transforms
        )
    static, streets = sh.STRtree(obstacles), sh.STRtree(roads)

    def exclude(area, tree):
        hits = tree.query(area, predicate="intersects")
        return area.difference(sh.union_all(tree.geometries.take(hits)))

    marks, records = [], {}
    cars = {f"Car{i}": [] for i in range(6)}
    for key, lot in sorted(lots.items()):
        if inspect_bays and not lot.intersects(sh.box(-460, -300, 215, 300)):
            continue
        if lot.area < 60:
            continue
        access = exclude(lot, static)
        free = exclude(access, streets).buffer(-0.08)
        if free.area < 2 * WIDTH * DEPTH:
            continue
        rng = np.random.default_rng(int(key.split("/")[1]))
        occupancy = rng.uniform(0.17, 0.47)
        bays = parked = 0
        for centres, along, outward in rows(lot, free, access):
            if inspect_bays:
                inspect_bays(key, centres, outward)
                continue
            marks.extend(paint(centres, along, outward))
            bays += len(centres)
            for p in centres:
                if rng.random() > occupancy:
                    continue
                variant = rng.choice(6, p=[0.09, 0.17, 0.24, 0.06, 0.23, 0.21])
                forward = outward if rng.random() < 0.63 else -outward
                pose = vehicle(
                    p + rng.uniform(-0.075, 0.075) * along, forward, ground, variant
                )
                if pose:
                    cars[f"Car{variant}"].append(pose)
                    parked += 1
        if bays:
            records[key] = {"bays": int(bays), "cars": parked}
    if inspect_bays:
        return
    xy = cut(np.array(marks)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 2))
    xyz = np.concatenate(
        [xy, ground(xy)[..., None] + PAVEMENT + 0.009], axis=-1
    ).astype("f")
    normal = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    xyz = xyz[normal[:, 2] > 1e-5]
    OUT.mkdir(parents=True, exist_ok=True)
    np.save(OUT / "stripes.npy", xyz)
    (OUT / "lots.json").write_text(json.dumps(records, indent=2))
    (OUT / "cars.json").write_text(
        json.dumps({k: np.round(v, 5).tolist() for k, v in cars.items()})
    )
    print(
        "Lots",
        len(records),
        "bays",
        sum(p["bays"] for p in records.values()),
        "cars",
        sum(map(len, cars.values())),
        "triangles",
        len(xyz),
    )


def export():
    import bpy
    from export import LIMIT, export_piece

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    triangles = np.load(OUT / "stripes.npy")
    files = []
    for i in range(0, len(triangles), LIMIT):
        xyz = triangles[i : i + LIMIT]
        rgba = np.ones((len(xyz), 3, 4), dtype="f")
        rgba[:, :, :3] = [0.58, 0.57, 0.51]
        path = OUT / f"SM_CF_BayPaint_{i // LIMIT}.fbx"
        files.append(export_piece(path, xyz, rgba, "BayPaint"))
    lots = json.loads((OUT / "lots.json").read_text())
    (OUT / "manifest.json").write_text(
        json.dumps({"files": files, "lots": lots}, indent=2)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", action="store_true")
    if parser.parse_args().export:
        export()
    else:
        layout()
