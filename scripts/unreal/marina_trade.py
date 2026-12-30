"""Ocean Village service edges, halls, flats and industrial units.

All wall indexes below refer to v2's immutable ENU face order. Loading
screens sit 95 mm proud of the v2 masonry to conceal its generic glazing;
no changes to release geometry, heights, thresholds or roof footprints.
"""

import hashlib
import json
from pathlib import Path

import numpy as np
import trimesh
from frontages import MODEL, REPORT
from marina_homes import DARK, GLASS, IVORY, NAVY, ZINC, arch, orient, sash, strip
from union_castle import Geometry

V2 = Path("runs/v2/glb/CityForge")
OLLECO = 184354988
BRIDGE = 185005943
GATE = 176646926
UNITS = 184997484
NEPTUNE = 184356096
YARD = 1465356954
TRAM = 1285063344
HALL = 184342426
FLATS = (184354982, 184354986)
IDS = {OLLECO, BRIDGE, GATE, UNITS, NEPTUNE, YARD, TRAM, HALL, *FLATS}
BUFF = (201, 165, 103)
CLAY = (163, 79, 56)
STONE = (186, 182, 164)
STEEL = (148, 160, 161)
SAGE = (147, 158, 133)


def shutter(m, x, z, w, h, trim):
    strip(m, x, z, w, h, 0.143, DARK)
    strip(m, x, z, w - 0.15, h - 0.12, 0.158, STEEL)
    for u in [x - w / 2, x + w / 2]:
        m.box(u, -0.152, z, 0.13, 0.202, h + 0.16, trim, "paint")
    m.box(x, -0.163, z + h, w + 0.26, 0.27, 0.214, trim, "paint")
    for t in np.arange(0.1, h - 0.14, 0.117):
        strip(m, x, z + t, w - 0.16, 0.018, 0.172, ZINC)
    m.box(x, -0.19, z + 0.031, w - 0.08, 0.068, 0.083, DARK, "plain")


def industrial(m, k, i, z, w, h):
    # Service elevations, including profiled metal overcladding and
    # exposed brick piers. Avoid the paired office strip on Bridge.
    brick = k == OLLECO or (k == BRIDGE and i in (6, 7, 10))
    skin = {BRIDGE: SAGE, TRAM: IVORY, UNITS: STONE}.get(k, STEEL)
    m.box(
        w / 2,
        -0.048,
        z,
        w,
        0.094,
        h,
        CLAY if brick else skin,
        "brick" if brick else "paint",
    )
    m.box(w / 2, -0.083, z, w, 0.097, 0.275, ZINC, "stone")
    m.box(
        w / 2,
        -0.123,
        z + h - 0.29,
        w,
        0.238,
        0.29,
        DARK if k == OLLECO else ZINC,
        "paint",
    )
    if not brick:
        for x in np.arange(0.145, w - 0.14, 0.31):
            strip(m, x, z + 0.29, 0.027, h - 0.585, 0.101, (116, 124, 120))
    if w > 2:
        m.box(0.18, -0.144, z, 0.094, 0.13, h - 0.217, DARK, "paint")
    if k == OLLECO:
        if i == 13:
            for x in (7.3, 13.24, 19.18):
                shutter(m, x, z, 5.28, 4.83, NAVY)
        elif i == 0:
            for j in range(6):
                x = (j + 0.5) * w / 6
                strip(m, x, z + 2.59, 2.25, 1.22, 0.111, IVORY)
                strip(m, x, z + 2.65, 2.1, 1.09, 0.121, GLASS, "glass")
                for u in [-0.52, 0, 0.52]:
                    strip(m, x + u, z + 2.65, 0.053, 1.09, 0.133, IVORY)
                m.box(x, -0.157, z + 2.51, 2.48, 0.27, 0.108, STONE, "stone")
        elif i in (6, 7, 12):
            shutter(m, w / 2, z, min(w * 0.7, 4.9), 4.14, ZINC)
    elif k == BRIDGE and i in (14, 15, 23, 25):
        count = max(1, int(w / 5.7))
        for j in range(count):
            shutter(
                m,
                (j + 0.5) * w / count,
                z,
                min(w / count * 0.72, 4.5),
                4.6,
                (141, 47, 41),
            )
    elif k == UNITS and i == 1:
        for x in [w * 0.27, w * 0.73]:
            shutter(m, x, z, 3.95, 3.94, NAVY)
    elif k == TRAM and i in (2, 4):
        shutter(m, w / 2, z, min(w * 0.74, 3.61), 2.17, ZINC)
    elif k == YARD and i == 1:
        shutter(m, w / 2, z, 3.64, 3.11, ZINC)
    elif k == GATE and i in (0, 3):
        # Roadside outlook and sheltered pedestrian entrance.
        m.box(w / 2, -0.264, z + 2.21, w, 0.61, 0.116, IVORY, "paint")
        for x in np.arange(0.89, w - 1.36, 1.24):
            strip(m, x, z + 0.927, 1.224, 1.154, 0.111, DARK)
            strip(m, x, z + 0.984, 1.147, 1.04, 0.123, GLASS, "glass")
        if i == 0:
            strip(m, w - 0.79, z, 1.02, 2.092, 0.184, NAVY)
            strip(m, w - 0.79, z + 0.99, 0.815, 1.038, 0.193, GLASS, "glass")
            m.box(w - 0.396, -0.211, z + 0.89, 0.118, 0.063, 0.074, IVORY, "paint")


def angled_balconies(m, x, z):
    # Council Canute Road appraisal, fig 27. The balcony's return
    # touches the wall at both corners. Five decks share one riser.
    for j in range(5):
        base = z + 3.071 * (j + 1)
        points = [
            (x - 1.598, -1.461),
            (x + 1.598, -0.848),
            (x + 1.598, -0.016),
            (x - 1.598, -0.016),
        ]
        for coords, dz in [(points, 0.042), (points[::-1], -0.117)]:
            m.poly([(u, v, base + dz) for u, v in coords], STONE, "stone")
        for a, b in zip(points, points[1:] + points[:1], strict=True):
            m.poly(
                [
                    (*a, base - 0.117),
                    (*b, base - 0.117),
                    (*b, base + 0.042),
                    (*a, base + 0.042),
                ],
                STONE,
                "stone",
            )
            if a[1] == b[1]:
                continue
            count = round(np.linalg.norm(np.subtract(a, b)) / 0.147)
            for i in range(count):
                u, v = np.array(a) + (np.subtract(b, a) * i / count)
                m.box(u, v, base, 0.032, 0.032, 1.055, DARK, "plain")
            m.poly(
                [
                    (*a, base + 1.016),
                    (*b, base + 1.016),
                    (*b, base + 1.081),
                    (*a, base + 1.081),
                ],
                DARK,
                "plain",
            )


def residential(m, k, i, z, w, h):
    if k == NEPTUNE:
        strip(m, w / 2, z, w, 3.017, 0.016, STONE, "ashlar")
        strip(m, w / 2, z + 3.017, w, h - 3.017, 0.016, BUFF, "buff")
        m.box(w / 2, -0.079, z + 3.01, w, 0.229, 0.131, IVORY, "stone")
        if i == 16:
            angled_balconies(m, w * 0.5, z)
            m.box(2.034, -0.588, z + 2.719, 3.65, 1.23, 0.19, ZINC, "paint")
    if w < 2:
        return
    m.box(w / 2, -0.09, z + h - 0.171, w, 0.235, 0.135, DARK, "paint")
    m.box(0.142, -0.092, z, 0.095, 0.122, h - 0.14, ZINC, "paint")
    if k == HALL:
        for x in [0.29, w - 0.29]:
            m.box(x, -0.061, z, 0.29, 0.179, h - 0.15, CLAY, "brick")
        for j in (1, 4):
            m.box(w / 2, -0.068, z + h * j / 5 - 0.033, w, 0.176, 0.096, STONE, "stone")
    if k in FLATS:
        m.box(w / 2, -0.063, z + h / 3 - 0.082, w, 0.147, 0.102, IVORY, "stone")
        if (k == FLATS[0] and i == 4) or (k == FLATS[1] and i == 7):
            m.box(w / 2, -0.611, z + 2.42, 2.66, 1.24, 0.193, IVORY, "paint")
            for u in [-1.176, 1.176]:
                m.box(w / 2 + u, -1.063, z, 0.166, 0.171, 2.42, CLAY, "brick")


def detail(scene, row):
    m = Geometry()
    k = int(row["id"][4:])

    def panels(name):
        key = name if k == HALL else "District_" + name
        mesh = scene.geometry[key]
        a, b = row["faces"][key]
        return mesh.vertices[mesh.faces[a:b:2]][:, :, [0, 2, 1]] * [1, -1, 1]

    office = []
    for i, (a, b, c) in enumerate(panels("Masonry")):
        w = orient(m, a, b)
        z = a[2]
        h = c[2] - z
        if k in {*FLATS, NEPTUNE, HALL}:
            residential(m, k, i, z, w, h)
        elif k == BRIDGE and i in (6, 7, 10):
            office.append((a[:2], np.array([b[1] - a[1], a[0] - b[0]]) / w))
            for x in np.arange(0.18, w - 0.05, 4.04):
                m.box(x, -0.076, z, 0.224, 0.195, h, CLAY, "brick")
            m.box(w / 2, -0.123, z + h - 0.36, w, 0.263, 0.36, DARK, "paint")
        else:
            industrial(m, k, i, z, w, h)
    if k in {*FLATS, NEPTUNE, HALL, BRIDGE}:
        for j, (a, b, c) in enumerate(panels("Glass")):
            w = orient(m, a, b)
            if k == BRIDGE and not any(
                abs((a[:2] - p) @ normal - 0.05) < 0.002
                and abs((b[:2] - p) @ normal - 0.05) < 0.002
                for p, normal in office
            ):
                continue
            h = c[2] - a[2]
            if h < 0.5 or w < 0.4:
                continue
            sash(m, a[2], w, h, j + k)
            if k in FLATS and a[2] < 5 and w < 2.4:
                arch(m, w / 2, c[2], w / 2, 0.079, IVORY)
    if k == UNITS:
        a, b, c = panels("Masonry")[0]
        orient(m, a, b)
        for x in np.linspace(2.68, 18.56, 4):
            for y in (3.18, 9.5):
                m.box(x, y, c[2], 1.727, 0.876, 0.066, ZINC, "paint")
                m.box(x, y, c[2] + 0.066, 1.594, 0.764, 0.068, GLASS, "glass")
    m.angles = [0]
    return m


def build():
    for name, digest in [("model.glb", MODEL), ("report.json", REPORT)]:
        with (V2 / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Requires original v2 {name}")
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    rows = json.loads((V2 / "report.json").read_bytes())["buildings"]
    wanted = {f"way/{k}" for k in IDS}
    return {b["id"]: detail(scene, b) for b in rows if b["id"] in wanted}
