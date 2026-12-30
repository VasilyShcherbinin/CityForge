"""Additional ENU street instances. Preserve the drivable lanes and terrain bytes."""

import json
from collections import defaultdict

import drive_ground as dg
import numpy as np
import parking
import shapely as sh
from realm_roads import detail
from realm_views import INPUT, OUT, heights
from shapely.affinity import translate

NAMES = {"Canute Road", "Channel Way", "Ocean Way", "Atlantic Close", "Pacific Close"}
SIZES = {
    "Bench": (0.43, 1.01),
    "Bin": (0.33, 0.33),
    "Bollard": (0.2, 0.2),
    "Rack": (0.15, 0.51),
    "Planter": (0.51, 0.91),
    "QuayLamp": (0.22, 0.22),
    "Tree": (0.55, 0.55),
    "Person": (0.36, 0.40),
    "Lamp": (0.22, 0.22),
}


def main():
    poses = json.loads((OUT / "poses.json").read_bytes())
    eyes = sh.MultiPoint([v["eye"][:2] for v in poses])
    ground = heights()
    data = INPUT.read_bytes()
    cells = (
        np.frombuffer(data, "u1", count=int(np.prod(dg.SHAPE))).reshape(dg.SHAPE).copy()
    )
    old = cells.copy()
    rng = np.random.default_rng(5134884)
    layout = defaultdict(list)
    placements = []
    shapes = []
    features = []
    for f in json.loads(dg.MAP.read_bytes())["features"]:
        g = translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        if g.intersects(sh.box(-520, -300, 235, 340)):
            features.append((g, f["properties"], f["id"]))
    roads = [
        (g, t, i)
        for g, t, i in features
        if t.get("highway") in dg.MOTOR
        and isinstance(g, sh.LineString)
        and "bridge" not in t
        and "tunnel" not in t
    ]
    selected = [j for j, (g, t, i) in enumerate(roads) if t.get("name") in NAMES]
    tree = sh.STRtree([g for g, t, i in roads])
    walls = sh.STRtree(
        [g for g, t, i in features if "building" in t or t.get("natural") == "water"]
    )
    paths = sh.STRtree(
        [
            g
            for g, t, i in features
            if t.get("highway")
            in ("footway", "path", "pedestrian", "cycleway", "steps")
            and isinstance(g, sh.LineString)
        ]
    )

    def busy(poly, allowed):
        w, s, e, n = poly.bounds
        i, j = int(2 * (w - dg.WEST)), int(2 * (dg.NORTH - n))
        x, y = np.meshgrid(
            np.arange(i, int(2 * (e - dg.WEST)) + 1),
            np.arange(j, int(2 * (dg.NORTH - s)) + 1),
        )
        ids = sh.contains_xy(poly, dg.WEST + x * 0.5 + 0.25, dg.NORTH - y * 0.5 - 0.25)
        return not ids.any() or np.any(cells[y[ids], x[ids]] != allowed)

    def add(label, p, yaw, src, lift=0.024, scale=1.0, pose=None):
        p = np.array(p, dtype=float)
        kind = label.rstrip("0123456789")
        f = np.array([np.cos(np.radians(yaw)), np.sin(np.radians(yaw))])
        a, b = (
            SIZES[kind]
            if kind != "Car"
            else ((2.18, 2.51, 2.4)[int(label[-1]) % 3], 1.16)
        )
        l, w = f * a * scale, f[::-1] * [-1, 1] * b * scale
        corners = p + np.array([-l - w, l - w, l + w, -l + w])
        shape = sh.Polygon(corners)
        collision = shape.buffer(0.18, quad_segs=2)
        if busy(collision, dg.PARKING if kind == "Car" else 0):
            return False
        if len(
            walls.query(
                shape, predicate="dwithin", distance=1.95 if kind == "Tree" else 0.28
            )
        ):
            return False
        if kind not in ("Person", "Car") and len(
            paths.query(shape, predicate="dwithin", distance=0.66)
        ):
            return False
        if shape.distance(eyes) < (2.6 if kind == "Tree" else 1.25):
            return False
        if any(shape.distance(other) < 0.36 for other in shapes):
            return False
        if kind == "Tree" and any(
            np.linalg.norm(p - np.array(q["xy"])) < 4.8
            for q in placements
            if q["label"].startswith(("Tree", "Lamp", "QuayLamp"))
        ):
            return False
        heights4 = ground(corners)
        if np.ptp(heights4) > (
            0.45 if kind == "Car" else 0.115 if kind == "Tree" else 0.08
        ):
            return False
        if pose is None:
            dz = 0.05 if kind == "Tree" else 0.012 if kind != "Person" else 0.008
            pose = [*p, ground(p) + lift - dz, yaw, 0, 0, scale]
        dg.stamp(cells, collision, dg.SOLID)
        layout[label].append(pose)
        shapes.append(shape)
        placements.append({"label": label, "xy": p.tolist(), "source": src})
        return True

    def person(p, angle, src, lift=0.025):
        add(
            f"Person{rng.integers(10)}",
            p,
            angle + rng.uniform(-10, 10),
            src,
            lift,
            rng.uniform(0.95, 1.045),
        )

    # Mapped pedestrian areas. Distances from the water edge and overhead
    # clearance were also checked against the active Village and Quay meshes.
    for start, end, sequence in [
        ((-135.79, 67.76), (-109.56, 90.93), "LPSBPBSPL"),
        ((-166.41, 71.79), (-153.9, 71.31), "LPBS"),
        ((-29, 144.36), (-13.01, 144.07), "PBSPL"),
        ((-5.01, 143.93), (6.99, 143.71), "LSPB"),
        ((74.98, 142.48), (86.98, 142.26), "BPSL"),
    ]:
        f = np.subtract(end, start)
        f = f / np.linalg.norm(f)
        yaw = np.degrees(np.arctan2(f[1], f[0]))
        for n, (p, c) in enumerate(
            zip(np.linspace(start, end, len(sequence)), sequence)
        ):
            add(
                {"S": "Bench", "P": "Planter", "B": "Bin", "L": "QuayLamp"}[c],
                p,
                yaw - 90,
                "way/262376856",
                0.034,
            )
            if n % 3 == 1:
                q = p + 2.1 * np.array([-f[1], f[0]])
                person(q, yaw, "way/262376856", 0.034)
                person(q + 0.85 * f, yaw, "way/262376856", 0.034)
    for p, q in [((109.96, 27.06), (116.07, 46.1)), ((137.98, -1.61), (151.97, -2.32))]:
        f = np.subtract(q, p)
        for point in np.linspace(p, q, 4)[1:]:
            person(point, np.degrees(np.arctan2(f[1], f[0])), "way/97569031", 0.034)
    for x, y in [(-157, 70), (-145, 68), (-139, 67), (-118, 81), (-113, 85)]:
        add("Bollard", [x, y], 0, "way/262376856", 0.034)

    def bays(key, centres, outward):
        for p in centres:
            if rng.random() > 0.60:
                continue
            variant = int(rng.integers(6))
            pose = parking.vehicle(p, outward * rng.choice([-1, 1]), ground, variant)
            if pose:
                add("Car" + str(variant), p, pose[3], key, pose=pose)

    parking.layout(inspect_bays=bays)

    # Use measured centreline tangents. Keep intersections, car park entrances
    # and the water side of narrow residential footways clear.
    for j in selected:
        line, t, key = roads[j]
        busy_road = t["name"] in {"Ocean Way", "Canute Road"}
        for d in np.arange(6.0, line.length - 4, 4.2):
            p, f, left = frame(line, d)
            angle = np.degrees(np.arctan2(f[1], f[0]))
            for sign in (-1, 1):
                edge = p + left * sign * 4.45
                if any(
                    k != j
                    for k in tree.query(
                        sh.Point(edge), predicate="dwithin", distance=5.7
                    )
                ):
                    continue
                yaw = angle - sign * 90
                n = round((d - 6) / 4.2) + (3 if sign < 0 else 0)
                if busy_road:
                    if n % 9 == 1 and rng.random() < 0.21:
                        for gap in [-1.05, 0, 1.05]:
                            add("Rack", edge + gap * f, angle, key)
                    elif n % 9 == 3 and rng.random() < 0.48:
                        add("Bin", edge, yaw, key)
                    elif n % 9 in (4, 7) and rng.random() < 0.53:
                        add("Planter", edge, yaw, key)
                    elif (
                        n % 9 == 5 and rng.random() < 0.53 and t["name"] == "Ocean Way"
                    ):
                        add("Bench", edge, yaw, key)
                    elif n % 9 == 2:
                        add(
                            f"Tree{rng.integers(4)}",
                            edge + 0.5 * left * sign,
                            angle,
                            key,
                            0.015,
                            rng.uniform(0.77, 0.96),
                        )
                    elif n % 9 == 6 and rng.random() < 0.52:
                        for gap in (-1, 1):
                            add("Bollard", edge + gap * f, angle, key)
                elif n % 8 == 2 and sign > 0:
                    add("Lamp", edge, yaw, key)
                elif n % 8 == 5 and rng.random() < 0.44:
                    add("Planter", edge, yaw, key)
                if rng.random() < (0.33 if busy_road else 0.18):
                    walk = edge + sign * left * rng.uniform(0.6, 1.6)
                    direction = angle + rng.choice([0, 180])
                    person(walk, direction, key)
                    if rng.random() < 0.35:
                        person(walk + left * 0.86 + f * 0.54, direction, key)
    detail(roads, selected, tree, ground, OUT, layout)
    if np.any((cells != old) & ~np.isin(old, [0, dg.PARKING])):
        raise ValueError("Road or obstacle was changed")
    (OUT / "layout.json").write_text(
        json.dumps({k: np.round(v, 5).tolist() for k, v in layout.items()})
    )
    (OUT / "placements.json").write_text(json.dumps(placements, indent=1))
    (OUT / "ground.bin").write_bytes(cells.tobytes() + data[cells.size :])
    print(
        "objects",
        len(placements),
        "new solid cells",
        np.sum(cells != old),
        {k: len(v) for k, v in layout.items()},
    )


def frame(line, d):
    p, a, b = sh.get_coordinates(
        sh.line_interpolate_point(
            line, [d, max(d - 0.36, 0), min(d + 0.36, line.length)]
        )
    )
    f = (b - a) / np.linalg.norm(b - a)
    return p, f, f[::-1] * [-1, 1]


if __name__ == "__main__":
    main()
