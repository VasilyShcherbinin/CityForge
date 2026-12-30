"""Captains Place, projected entrances and stepped gables on release wall planes."""

import json

import numpy as np
import trimesh
from marina_homes import DARK, IVORY, V2, WHITE, orient, strip
from photo_captains import BLUE, BRICK, canopy, door, lights
from union_castle import Geometry

# One record for each wall run. Some frontages have two or three separate
# release wall panels. Identify the outward front by its local east/north tangent.
WAYS = {
    79: 184340978,
    80: 184341007,
    81: 184340994,
    82: 184341003,
    83: 184341001,
    84: 184341010,
    85: 184341005,
    87: 184340956,
    92: 184340964,
    93: 184340967,
    108: 368686463,
    109: 368686529,
    110: 368686703,
    111: 368687066,
    112: 368687241,
    113: 368687299,
}
suppress_homes = {f"way/{i}" for i in WAYS.values()}
OAK = (88, 56, 50)
TILE = (113, 84, 73)


def walls(scene, row, no):
    mesh = scene.geometry["Masonry"]
    a, b = row["faces"]["Masonry"]
    tri = mesh.vertices[mesh.faces[a:b:2]][:, :, [0, 2, 1]] * [1, -1, 1]
    axis = (
        np.array([0.31, 0.95])
        if no <= 85
        else np.array([-0.31, -0.95])
        if no in (92, 93)
        else np.array([0.95, -0.31])
    )
    out = axis[::-1] * [1, -1]
    centre = np.array(row["target"])
    selected = [
        p
        for p in tri
        if (p[1, :2] - p[0, :2]) @ axis > 0.37 and (p[0, :2] - centre) @ out > 2
    ]
    selected.sort(key=lambda p: p[0, :2] @ axis)
    return selected


def backing(m, w, z, h, d):
    m.box(w / 2, -d / 2, z - 0.124, w - 0.011, d, h + 0.117, BRICK, "brick")
    m.box(w / 2, -d - 0.04, z + h - 0.093, w, 0.118, 0.119, IVORY, "paint")
    m.box(0.065, -d - 0.042, z, 0.059, 0.069, h - 0.105, DARK, "metal")


def porches(m, panels, no):
    first = panels[0][0]
    last = panels[-1]
    # No 84 splits the projecting porch into two collinear sections.
    width = orient(m, first, panels[-2][1])
    z = first[2]
    h = last[2, 2] - z
    d = 0.235
    backing(m, width, z, h, d)
    # Mask the previous entry hood with a deep, plastered lean-to and
    # put the door to the left, as seen at 79, 81, 83 and 85.
    front = 0.986
    m.box(width / 2, -front / 2, z - 0.10, width - 0.049, front, 2.402, IVORY, "plain")
    canopy(m, width / 2, z + 2.225, width - 0.045, front + 0.176)
    x = width * 0.35
    door(m, x, z, front + 0.046, WHITE if no in (79, 81) else OAK)
    m.box(x + 0.718, -front - 0.067, z + 1.603, 0.112, 0.152, 0.217, DARK, "metal")
    m.box(width - 0.095, -front - 0.034, z, 0.062, 0.083, 2.32, DARK, "metal")
    lights(m, width / 2, z + h - 1.299, 1.201, 1.043, d + 0.021)
    # The stock OSM footprint extrudes the ground-level porch through the
    # first floor. Return the adjacent brick face to the same plane above.
    w = orient(m, *last[:2])
    reach = np.linalg.norm(last[0, :2] - panels[-2][1, :2]) + d
    backing(m, w, z, h, 0.179)
    lights(m, w / 2, z + 0.674, 1.15, 1.244, 0.205, True)
    m.box(w / 2, -reach / 2, z + 2.745, w - 0.02, reach, h - 2.756, BRICK, "brick")
    m.box(w / 2, -reach - 0.026, z + h - 0.09, w, 0.11, 0.112, IVORY, "paint")
    lights(m, w / 2, z + h - 1.41, 1.144, 1.195, reach + 0.02)
    # Short return of the dark roof over the otherwise open infill.
    m.poly(
        [
            (0, -reach - 0.11, z + h),
            (w, -reach - 0.11, z + h),
            (w, 0.23, z + h + 0.65),
            (0, 0.23, z + h + 0.65),
        ],
        TILE,
        "tile",
    )


def balcony(m, x, z, d, width, solid):
    depth = 1.328
    face = d + depth
    m.box(x, -d - depth / 2, z - 0.121, width, depth, 0.144, (153, 133, 112), "stone")
    for side in (-1, 1):
        xx = x + side * (width / 2 - 0.071)
        if solid:
            m.box(xx, -d - depth / 2, z - 2.884, 0.155, depth, 3.927, BRICK, "brick")
        else:
            m.box(xx, -d - depth / 2, z, 0.113, depth, 1.06, BRICK, "brick")
        m.box(xx, -d - depth / 2, z + 1.05, 0.152, depth + 0.071, 0.052, DARK, "metal")
    for j in range(18):
        m.box(
            x + (j / 17 - 0.5) * (width - 0.18),
            -face + 0.04,
            z,
            0.031,
            0.03,
            1.066,
            DARK,
            "metal",
        )
    for dz in [0.072, 0.899, 1.035]:
        m.box(x, -face + 0.037, z + dz, width - 0.1, 0.082, 0.054, DARK, "metal")


def transition(m, no, w, z, h):
    # Dark garage at 92, blue at 93. Both are directly under the balcony.
    d = 0.607
    backing(m, w, z, h, d)
    left = no in (92, 93)
    entry = w * (0.241 if left else 0.259)
    bay = 0.745 * w
    door(m, entry, z, d + 0.061, OAK)
    canopy(m, entry, z + 2.209, 1.765, d + 1.081)
    lights(m, entry, z + 3.238, 1.111, 1.224, d + 0.029, True)
    lights(m, bay, z + 2.936, 1.167, 1.688, d + 0.029, True)
    lights(m, bay, z + h - 1.293, 1.095, 1.047, d + 0.021)
    if left:
        width = min(w * 0.47, 2.254)
        strip(m, bay, z, width, 2.221, d + 0.036, DARK)
        strip(
            m,
            bay,
            z + 0.048,
            width - 0.08,
            2.095,
            d + 0.041,
            BLUE if no == 93 else (52, 51, 53),
        )
        for i in range(1, 21):
            strip(
                m,
                bay + (0.5 - i / 21) * (width - 0.08),
                z + 0.05,
                0.012,
                2.085,
                d + 0.054,
                DARK,
            )
        m.box(bay, -d - 0.077, z + 0.88, 0.144, 0.047, 0.042, IVORY, "metal")
    else:
        lights(m, bay, z + 0.674, 1.261, 1.347, d + 0.035)
    balcony(m, bay, z + 2.899, d, w * 0.477, not left)


def gable(m, w, z, h, d):
    e = z + h - 0.024
    top = e + 1.334
    for depth in [d, d + 0.081]:
        m.poly([(0, -depth, e), (w, -depth, e), (w / 2, -depth, top)], BRICK, "brick")
    for start, end, a, b in ((-0.077, w / 2, e, top), (w / 2, w + 0.077, top, e)):
        m.poly(
            [
                (start, -d - 0.192, a),
                (end, -d - 0.192, b),
                (end, 1.91, b),
                (start, 1.91, a),
            ],
            TILE,
            "tile",
        )
        m.poly(
            [
                (start, -d - 0.192, a - 0.107),
                (end, -d - 0.192, b - 0.107),
                (end, -d - 0.192, b + 0.034),
                (start, -d - 0.192, a + 0.034),
            ],
            IVORY,
            "paint",
        )
        for side in (start, end):
            if side == w / 2:
                continue
            m.box(side, 0.62, e - 0.1, 0.076, 2.714, 0.126, DARK, "metal")


def projecting_bay(m, no, panels):
    p = max(panels, key=lambda p: np.linalg.norm(p[1] - p[0]))
    w = orient(m, *p[:2])
    z = p[0, 2]
    h = p[2, 2] - z
    d = 0.603
    backing(m, w, z, h, d)
    if no == 113:
        # Narrow return at the west end. Retain the v2 roof there.
        for x in (w * 0.257, w * 0.743):
            lights(m, x, z + h - 1.352, 1.037, 1.11, d + 0.032)
            lights(m, x, z + 3.178, 1.037, 1.228, d + 0.032, True)
        lights(m, w * 0.295, z + 0.689, 1.12, 1.152, d + 0.032)
        door(m, w * 0.764, z, d + 0.066, OAK)
        canopy(m, w * 0.764, z + 2.201, 1.534, d + 1.125)
        return
    gable(m, w, z, h, d)
    lights(m, w / 2, z + h - 1.662, 1.284, 1.247, d + 0.022)
    lights(m, w / 2, z + 3.088, 1.343, 1.279, d + 0.022, True)
    if no == 112:
        strip(m, w / 2, z, 2.45, 2.217, d + 0.025, IVORY)
        for j in range(22):
            strip(
                m,
                w / 2 + (j - 10.5) * 0.105,
                z + 0.04,
                0.018,
                2.111,
                d + 0.043,
                (191, 190, 181),
            )
    else:
        lights(m, w / 2, z + 0.025, 2.041, 2.096, d + 0.036)
        for sign in (-1, 1):
            strip(m, w / 2 + sign * 0.538, z + 0.073, 0.057, 2.062, d + 0.108, IVORY)
    # Right-hand recessed door falls on the joint between party walls.
    x = w + 0.52
    m.box(x, 0.897, z, 1.021, 1.052, 2.314, BRICK, "brick")
    door(m, x, z, -0.302, OAK)
    canopy(m, x, z + 2.249, 1.006, 0.64)


def build():
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    rows = {
        r["id"]: r for r in json.loads((V2 / "report.json").read_bytes())["buildings"]
    }
    out = {}
    for no, osm in WAYS.items():
        key = f"way/{osm}"
        m = Geometry()
        panels = walls(scene, rows[key], no)
        if no <= 85:
            porches(m, panels, no)
        elif no >= 110:
            projecting_bay(m, no, panels)
        else:
            a, b, c = panels[0]
            w = orient(m, a, b)
            z = a[2]
            h = c[2] - z
            if no == 87:
                # Short v2 eaves require a reduced upper light.
                backing(m, w, z, h, 0.188)
                m.box(w * 0.745, -0.669, z - 0.10, 2.35, 1.338, 2.38, IVORY, "plain")
                canopy(m, w * 0.745, z + 2.196, 2.347, 1.495)
                door(m, w * 0.745 - 0.34, z, 1.388, DARK)
                lights(m, w * 0.245, z + 0.69, 1.22, 1.235, 0.224, True)
                for x in (w * 0.25, w * 0.75):
                    lights(m, x, z + h - 1.09, 1.21, 0.913, 0.228)
            else:
                transition(m, no, w, z, h)
        m.angles = [0]
        out[key] = m
    return out
