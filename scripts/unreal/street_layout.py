"""Place an illustrative layer on the exact Southampton v2 terrain. Run at repository root."""

import json
import struct
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.affinity import translate

from cityforge.ocean.itchen import DECK, FRAME, MAP
from cityforge.ocean.terrain import Terrain

PROJECT = Path("unreal/CityForge")
OUT = PROJECT / "Saved/StreetInputs"
STREETS = {"primary", "secondary", "tertiary", "residential", "unclassified", "trunk"}
BUSY = {
    "Canute Road",
    "Terminus Terrace",
    "Ocean Way",
    "Platform Road",
    "Victoria Road",
    "High Street",
    "Briton Street",
    "Oxford Street",
    "Saltmarsh Road",
}


def trees():
    """Recover the two horizontal caps of each 35 cm trunk, even across FBX splits."""
    caps = []
    for path in sorted((PROJECT / "Data").glob("CF_*_garden_*.fbx")):
        data = path.read_bytes()
        token = b"\x08Verticesd"
        pos = data.index(token) + len(token)
        n, encoding, size = struct.unpack_from("<III", data, pos)
        buf = data[pos + 12 : pos + 12 + size]
        xyz = (
            np.frombuffer(zlib.decompress(buf) if encoding else buf, "<f8", n).reshape(
                -1, 3, 3
            )
            / 100
        )
        valid = np.all(abs(np.ptp(xyz, axis=1) - [0.35, 0.35, 0]) < 0.001, axis=1)
        caps.extend((xyz[valid].min(1) + xyz[valid].max(1)) / 2)
    trunks = defaultdict(list)
    for x, y, z in caps:
        trunks[round(x, 3), round(y, 3)].append(z)
    if len(trunks) != 7008 or any(len(z) != 4 for z in trunks.values()):
        raise ValueError("Unexpected garden geometry. Use the v2 release.")
    return trunks


def main():
    rng = np.random.default_rng(110840)
    OUT.mkdir(exist_ok=True, parents=True)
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
    obstacles = sh.STRtree(
        [g for g, t in features.values() if "building" in t] + [water]
    )
    roads, walks = [], []
    for key, (line, t) in features.items():
        if (
            key == DECK
            or not isinstance(line, sh.LineString)
            or t.get("tunnel") == "yes"
            or t.get("bridge") == "yes"
        ):
            continue
        if t.get("highway") in STREETS | {"service"}:
            roads.append((line, t))
        elif t.get("highway") in {"pedestrian", "footway", "path"}:
            walks.append((line, t))
    road_index = sh.STRtree([line for line, _ in roads])
    layout = defaultdict(list)
    for (x, y), zs in trees().items():
        size = np.clip((max(zs) - min(zs)) / 4.95, 0.65, 1.44)
        layout[f"Tree{rng.integers(4)}"].append(
            [x, y, min(zs) - 0.04, rng.uniform(-180, 180), 0, 0, size]
        )
    surfaces = defaultdict(list)
    lamp_sites = []
    occupied = defaultdict(list)

    def allowed(pos, gap, radius):
        if not FRAME.contains(sh.Point(pos)) or len(
            obstacles.query(sh.Point(pos), predicate="dwithin", distance=radius)
        ):
            return False
        i, j = np.floor(pos / 6).astype(int)
        for u in range(i - 1, i + 2):
            for v in range(j - 1, j + 2):
                if any(
                    np.linalg.norm(p - pos) < max(gap, d) for p, d in occupied[u, v]
                ):
                    return False
        occupied[i, j].append((pos, gap))
        return True

    def add_person(pos, fwd, lift):
        if len(
            road_index.query(sh.Point(pos), predicate="dwithin", distance=3.95)
        ) or not allowed(pos, 1.05, 0.5):
            return
        a = (
            np.degrees(np.arctan2(fwd[1], fwd[0]))
            + rng.choice([0, 180])
            + rng.uniform(-14, 14)
        )
        layout[f"Person{rng.integers(10)}"].append(
            [*pos, ground(pos) + lift, a, 0, 0, rng.uniform(0.965, 1.035)]
        )

    def pose(line, d):
        a, b, p = [
            np.array(line.interpolate(max(0, x)).coords[0])
            for x in (d - 0.5, d + 0.5, d)
        ]
        f = (b - a) / max(0.001, np.linalg.norm(b - a))
        return p, f, np.array([-f[1], f[0]])

    def strip(role, p, f, side, length, width):
        l, w = f * length / 2, side * width / 2
        surfaces[role].append([p - l - w, p + l - w, p + l + w, p - l + w])

    for i, (line, t) in enumerate(roads):
        if (
            line.length < 12
            or t["highway"] == "service"
            or t.get("junction") == "roundabout"
        ):
            continue
        busy = t.get("name") in BUSY
        main_road = busy or t["highway"] in {
            "primary",
            "secondary",
            "tertiary",
            "trunk",
        }
        for d in np.arange(5, line.length - 4, 6):
            p, f, left = pose(line, d)
            if any(
                k != i
                for k in road_index.query(
                    sh.Point(p), predicate="dwithin", distance=5.5
                )
            ):
                continue
            if main_road and not t.get("oneway") in ("yes", "-1"):
                strip("line", p, f, left, 2.0, 0.105)
            for sign in [-1, 1]:
                side = left * sign
                edge = p + side * 3.55
                ok = not any(
                    k != i
                    for k in road_index.query(
                        sh.Point(edge), predicate="dwithin", distance=5.3
                    )
                )
                if main_road and ok and t.get("name"):
                    for offset in [3.16, 3.33]:
                        strip("yellow", p + side * offset, f, left, 5.985, 0.079)
                    strip("curb", edge + side * 0.065, f, left, 5.98, 0.15)
                    if int((d - 5) / 6) % 6 == (0 if sign == 1 else 3):
                        lamp_sites.append((edge + 0.28 * side, -side))
                    if rng.random() < 0.24:
                        strip("drain", p + side * 3.45, f, left, 0.5, 0.18)
                if ok and rng.random() < (0.24 if busy else 0.045):
                    add_person(p + side * rng.uniform(4.1, 4.85), f, 0.02)
                if rng.random() > (0.19 if busy else 0.081 if main_road else 0.045):
                    continue
                # Positive offset travels along the mapped line, in the left lane.
                direction = sign
                if t.get("oneway") in ("yes", "-1"):
                    direction = -1 if t["oneway"] == "-1" else 1
                pos = p + side * rng.uniform(1.57, 1.94)
                if not allowed(pos, 5.75, 2.45):
                    continue
                forward = f * direction
                right = -left * direction
                z = ground(
                    [
                        pos + forward * 1.37,
                        pos - forward * 1.37,
                        pos + right * 0.78,
                        pos - right * 0.78,
                    ]
                )
                if abs(z[0] - z[1]) > 0.38 or abs(z[2] - z[3]) > 0.18:
                    continue
                pitch, roll = np.degrees(
                    np.arctan([(z[0] - z[1]) / 2.74, (z[3] - z[2]) / 1.56])
                )
                yaw = np.degrees(np.arctan2(forward[1], forward[0]))
                layout[f"Car{rng.integers(6)}"].append(
                    [*pos, z.mean() + 0.05, yaw, pitch, roll, 1.0]
                )
    for line, t in walks:
        for d in np.arange(rng.uniform(2, 21), line.length - 1, 24):
            p, f, left = pose(line, d)
            if rng.random() < (0.53 if np.linalg.norm(p) < 520 else 0.18):
                add_person(p, f, 0.026)
                if rng.random() < 0.32:
                    add_person(p + left * 0.85 + f * 0.75, f, 0.026)
    # Set back the column from the kerb and keep the head over the road.
    poles = []
    for p, direction in lamp_sites:
        if not allowed(p, 1.1, 0.6) or any(
            np.linalg.norm(p - q) < 16 for q in poles[-30:]
        ):
            continue
        poles.append(p)
        angle = np.degrees(np.arctan2(direction[1], direction[0]))
        layout["Lamp"].append([*p, ground(p) - 0.03, angle, 0, 0, 1])
    data = {}
    for role, quads in surfaces.items():
        q = np.array(quads)
        # Break each strip into sections to follow the triangulated 8 m lattice.
        n = {"drain": 1, "line": 3}.get(role, 8)
        pairs = np.linspace(q[:, [0, 3]], q[:, [1, 2]], n + 1, axis=1)
        height = 0.103 if role == "curb" else 0.064
        v = np.concatenate([pairs, ground(pairs)[..., None] + height], axis=-1)
        tris = np.concatenate([v[:, :-1], v[:, 1:]], axis=2)[
            :, :, [0, 2, 3, 0, 3, 1]
        ].reshape(-1, 3, 3)
        if role == "curb":
            walls = []
            for j in [0, 1]:
                a, b = v[:, :-1, j], v[:, 1:, j]
                drop = np.array([0, 0, 0.105])
                walls.append(
                    np.stack([a, b - drop, b, a, a - drop, b - drop], axis=2).reshape(
                        -1, 3, 3
                    )
                )
            tris = np.concatenate([tris, *walls])
        data[role] = tris.astype("f")
    np.savez(OUT / "markings.npz", **data)
    print("triangles", {k: len(v) for k, v in data.items()})
    print("instances", {k: len(v) for k, v in layout.items()})
    (OUT / "layout.json").write_text(
        json.dumps({k: np.round(v, 5).tolist() for k, v in layout.items()})
    )


if __name__ == "__main__":
    main()
