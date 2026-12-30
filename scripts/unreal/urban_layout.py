"""Classify v2 residual lawn and drape supplementary OSM features, in ENU metres."""

import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image, ImageDraw
from shapely.affinity import translate

from cityforge.ocean.itchen import FRAME, MAP, STADIUM
from cityforge.ocean.terrain import Terrain

SAVED = Path("unreal/CityForge/Saved")
OUT = SAVED / "Urban"
WEST, NORTH, SPAN, RES = -2560, 2560, 4096, 8192
HARD = {"paving": 1, "yard": 2, "aggregate": 3}
GREEN = {"green", "wood"}


def pixel(xy):
    return ((np.asarray(xy) - [WEST, NORTH]) * [RES / SPAN, -RES / SPAN]).astype(int)


def read(path):
    return {
        f["id"]: (
            translate(sh.geometry.shape(f["geometry"]), -442960, -110840),
            f["properties"],
        )
        for f in json.loads(path.read_text(encoding="utf8"))["features"]
    }


def parts(g, kind):
    if isinstance(g, kind):
        yield g
    elif hasattr(g, "geoms"):
        for child in g.geoms:
            yield from parts(child, kind)


def cover_map(groups):
    # Separate masks preserve underlying materials inside multipolygon holes.
    cover = np.zeros((RES, RES), dtype="uint8")
    for group, polys in groups:
        layer = Image.new("1", (RES, RES))
        draw = ImageDraw.Draw(layer)
        for poly in parts(sh.union_all(polys).intersection(FRAME), sh.Polygon):
            draw.polygon(pixel(poly.exterior.coords).ravel().tolist(), fill=1)
            for ring in poly.interiors:
                draw.polygon(pixel(ring.coords).ravel().tolist(), fill=0)
        cover[np.asarray(layer)] = HARD.get(group, 0)
    return cover


def classify(features, extra):
    # Narrow gaps between hard footways and buildings often defaulted to garden.
    # Treat housing back gardens differently from commercial service yards.
    front, streets, yards, rails = [], [], [], []
    for g, t in features.values():
        if "building" in t:
            if t["building"] in {
                "industrial",
                "warehouse",
                "hangar",
                "garages",
                "service",
            }:
                yards.append(g.buffer(13))
            elif t["building"] not in {
                "house",
                "terrace",
                "detached",
                "semidetached_house",
                "garage",
                "shed",
                "church",
                "chapel",
            }:
                front.append(g.buffer(6 if g.area < 450 else 9))
        if t.get("bridge") == "yes" or t.get("tunnel") == "yes":
            continue
        if t.get("highway") in {
            "primary",
            "secondary",
            "tertiary",
            "trunk",
            "residential",
            "unclassified",
            "living_street",
            "pedestrian",
        }:
            streets.append(g.buffer(8.2))
        elif t.get("highway") == "service":
            streets.append(g.buffer(4.9))
        if t.get("railway") == "rail":
            rails.append(g.buffer(5.2))
    # Back-of-stand apron. The pitch is protected independently.
    yards.append(sh.Polygon(features[STADIUM][0].exterior).buffer(18))
    return cover_map(
        [
            ("paving", front + streets),
            ("yard", yards),
            ("aggregate", rails),
            *((k, extra[k]) for k in (*HARD, *sorted(GREEN))),
        ]
    )


def planting(features, extra, ground, cover, water):
    rng = np.random.default_rng(27700)
    keep = defaultdict(list)
    blocked = [water.buffer(1)]
    for g, t in features.values():
        if "building" in t or t.get("amenity") == "parking":
            blocked.append(g.buffer(2.25))
        elif "highway" in t:
            blocked.append(
                g.buffer(
                    1.35
                    if t["highway"] in {"path", "footway", "cycleway", "steps"}
                    else 3
                    if t["highway"] == "service"
                    else 4
                )
            )
        elif t.get("railway") == "rail":
            blocked.append(g.buffer(3.5))
    blocked.append(sh.Polygon(features[STADIUM][0].exterior))
    index = sh.STRtree(blocked)
    occupied = defaultdict(list)
    counts = defaultdict(int)

    def accept(x, y, spacing):
        i, j = int(x // 5), int(y // 5)
        if any(
            (x - u) ** 2 + (y - v) ** 2 < spacing**2
            for a in range(i - 1, i + 2)
            for b in range(j - 1, j + 2)
            for u, v in occupied[a, b]
        ):
            return False
        occupied[i, j].append((x, y))
        return True

    def add(p, kind):
        if not FRAME.contains(p) or len(index.query(p, predicate="intersects")):
            return
        x, y = p.coords[0]
        if not accept(x, y, 4):
            return
        counts[kind] += 1
        keep[f"Tree{rng.integers(4)}"].append(
            [
                x,
                y,
                float(ground([x, y])) - 0.05,
                rng.uniform(-180, 180),
                0,
                0,
                rng.uniform(0.88, 1.42),
            ]
        )

    for p in extra["tree"]:
        add(p, "tree")
    for row in extra["tree_row"]:
        for d in np.arange(1, row.length, 7.5):
            add(row.interpolate(d), "row")
    for poly in extra["wood"]:
        g = poly.intersection(FRAME)
        if g.is_empty:
            continue
        for x, y in rng.uniform(
            g.bounds[:2], g.bounds[2:], (int(sh.box(*g.bounds).area / 38), 2)
        ):
            if sh.contains_xy(g, x, y):
                add(sh.Point(x, y), "wood")
    for key, rows in json.loads(
        (SAVED / "StreetInputs/layout.json").read_text()
    ).items():
        if not key.startswith("Tree"):
            continue
        for row in rows:
            i, j = pixel(row[:2])
            if cover[j, i] or not accept(*row[:2], 3.2):
                continue
            keep[key].append(row)
            counts["retained"] += 1
    # Canute Road photographs show a tree and a clipped hedge east of the entry.
    keep["Tree2"].append(
        [-482.45, 158.45, float(ground([-482.45, 158.45])) - 0.04, 28, 0, 0, 1.36]
    )
    for x in np.arange(-488.1, -477.2, 0.38):
        y = 157.36 + rng.uniform(-0.13, 0.13)
        keep[f"Tree{rng.integers(4)}"].append(
            [
                x,
                y,
                float(ground([x, y])) - 0.61,
                rng.uniform(-180, 180),
                0,
                0,
                rng.uniform(0.22, 0.27),
            ]
        )
    print("Planting", dict(counts))
    (OUT / "trees.json").write_text(json.dumps(keep))


def boundaries(extra, ground, features, water):
    # Posts and two rails are a scale proxy for fences with unknown construction.
    rng = np.random.default_rng(3519614)
    lines = defaultdict(list)
    block = [water.buffer(0.1)]
    for g, t in features.values():
        h = t.get("highway")
        if "building" in t:
            block.append(g.buffer(0.12))
        if h and t.get("bridge") != "yes" and t.get("tunnel") != "yes":
            block.append(
                g.buffer(
                    1
                    if h in {"path", "footway", "cycleway", "steps"}
                    else 2.2
                    if h == "service"
                    else 3.55
                )
            )
    index = sh.STRtree(block)
    for kind in ("wall", "fence", "hedge"):
        for feature in extra[kind]:
            g = feature.intersection(FRAME)
            nearby = index.query(g, predicate="intersects")
            if len(nearby):
                g = g.difference(sh.union_all(index.geometries[nearby]))
            for line in parts(g, sh.LineString):
                if line.length < 0.65:
                    continue
                xy = np.asarray(line.segmentize(2.5).coords)
                lines[kind].extend(np.stack([xy[:-1], xy[1:]], axis=1))
    mesh = []
    colors = []

    def beams(a, b, w, lo, hi, color):
        u = b - a
        n = np.column_stack((-u[:, 1], u[:, 0], np.zeros(len(u))))
        n *= w * 0.5 / np.linalg.norm(n, axis=1, keepdims=True)
        p = np.stack([a - n, b - n, b + n, a + n], axis=1)
        v = np.concatenate([p + [0, 0, lo], p + [0, 0, hi]], axis=1)
        faces = [[4, 5, 6], [4, 6, 7]]
        for k in range(4):
            q = (k + 1) % 4
            faces.extend([[k, q, q + 4], [k, q + 4, k + 4]])
        mesh.append(v[:, faces].reshape(-1, 3, 3))
        colors.append(
            np.repeat(
                np.array(color) + rng.normal(0, 4, (len(a), 1)), len(faces), axis=0
            )
        )

    for kind, segments in lines.items():
        pts = np.array(segments)
        pts = pts[np.linalg.norm(pts[:, 1] - pts[:, 0], axis=1) > 0.08]
        a, b = np.concatenate([pts, ground(pts)[..., None]], axis=2).transpose(1, 0, 2)
        if kind == "wall":
            beams(a, b, 0.26, -0.13, 1.05, [130, 86, 68])
            beams(a, b, 0.31, 1.05, 1.13, [172, 164, 147])
        elif kind == "hedge":
            beams(a, b, 0.76, -0.08, 1.03, [62, 85, 37])
            beams(a, b, 0.67, 1.03, 1.15, [79, 106, 48])
        else:
            u = b - a
            u *= 0.035 / np.linalg.norm(u, axis=1, keepdims=True)
            beams(a - u, a + u, 0.07, -0.09, 1.27, [63, 74, 74])
            for h in (0.42, 1.18):
                beams(a, b, 0.047, h, h + 0.055, [60, 72, 73])
    np.savez(
        OUT / "boundary.npz",
        tri=np.concatenate(mesh).astype("f"),
        colors=np.clip(np.concatenate(colors), 0, 255),
    )
    print("Boundary triangles", sum(map(len, mesh)))


def materials():
    """Seamless 4.8 m samples. Staggered 600 x 400 mm flags with recessed joints."""
    from scipy.ndimage import gaussian_filter

    rng = np.random.default_rng(1142)
    n = 1536

    def noise(s):
        a = gaussian_filter(rng.standard_normal((n, n), dtype="f"), s, mode="wrap")
        return a / a.std()

    y, x = np.indices((n, n), dtype=np.int32)
    x = (x + (y // 128 % 2) * 96) % n
    d = np.minimum(
        np.minimum(x % 192, 191 - x % 192), np.minimum(y % 128, 127 - y % 128)
    )
    grit = noise(0.45)
    age = noise(21)
    slab = (
        rng.normal(0, 6, (12, 8))[y // 128, x // 192]
        + grit * 9
        + age * 5
        + noise(3) * 3
    )
    slab += np.where(d + grit * 0.24 < 1, -52, np.where(d == 1, 7, 0))
    for name, base, tone in [
        ("Flags", [157, 152, 142], slab),
        ("Service", [98, 96, 92], grit * 15 + age * 5 + noise(2) * 6),
        ("Ballast", [117, 105, 91], grit * 12 + age * 4 + noise(2) * 23),
    ]:
        Image.fromarray(
            np.clip(base + tone[:, :, None], 0, 255).astype("uint8")
        ).resize((1024, 1024), Image.Resampling.LANCZOS).save(OUT / f"T_{name}.png")


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    features = read(MAP)
    extra = defaultdict(list)
    for g, t in read(MAP.with_name("landcover.geojson")).values():
        extra[t["cover"]].append(g)
    cover = classify(features, extra)
    Image.fromarray(
        np.array([[0, 0, 0], [255, 0, 0], [0, 255, 0], [0, 0, 255]], dtype=np.uint8)[
            cover
        ]
    ).save(OUT / "T_LandUse.png")
    water = sh.union_all(
        [g for g, t in features.values() if t.get("natural") == "water"]
    ).intersection(FRAME)
    ground = Terrain(water, features["way/497396512"][0])
    planting(features, extra, ground, cover, water)
    boundaries(extra, ground, features, water)
    materials()


if __name__ == "__main__":
    main()
