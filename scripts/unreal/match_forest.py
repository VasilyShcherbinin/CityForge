"""Forest View upper terrace, Cement Terrace corner and Maddison Street."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from match_castle import INK, LIME, PALE, RED, SLATE, sash, trim
from old_west import lights
from precinct_north import frame, rod
from west_bugle import zone

BUFF = "way/184118523"
CORNER = "way/1485140460"
WHITE = "way/184118519"
NORTH = "way/184118526"
END = "way/184118528"
SIX = "way/184118533"
THREE = "way/184118530"
TWO = "way/184118527"
ONE = "way/184118531"
RANGE = "way/184118517"

FOREST = {BUFF, WHITE, NORTH, END}
MAD = {SIX, THREE, TWO, ONE}
KEYS = FOREST | MAD | {RANGE, CORNER}
REPLACE = KEYS - {CORNER}
STOCK = (157, 131, 88)
TILE = (138, 73, 51)
LEAD = (73, 68, 64)
LINTEL = (202, 184, 145)
PLASTER = (219, 215, 204)
WOOD = (89, 62, 51)


@lru_cache
def plans():
    return {
        r["id"]: np.array(r["outline"][0])
        for r in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
        if r["id"] in KEYS
    }


def rounded(m, x, z, w, rise, d, c):
    arc = [
        (x + w / 2 * math.cos(t), -d, z + rise * math.sin(t))
        for t in np.linspace(0, math.pi, 17)
    ]
    for a, b in pairwise(arc):
        m.poly([(x, -d, z), a, b], INK, "glass")
        rod(m, a, b, 0.091, c, 6)


def portal(m, x):
    trim(m, x, 9.674, 1.73, 3.404, 0.25, PLASTER)
    rounded(m, x, 12.024, 1.113, 0.64, 0.302, PALE)
    trim(m, x, 9.99, 1.123, 2.05, 0.321, INK)
    for off in [-0.246, 0.246]:
        for z in [10.42, 11.29]:
            trim(m, x + off, z, 0.392, 0.599, 0.342, (64, 57, 51))
    for s in [-1, 1]:
        trim(m, x + s * 0.717, 9.81, 0.281, 2.214, 0.423)
        for z in [9.992, 11.954, 12.022]:
            trim(m, x + s * 0.717, z, 0.372, 0.074, 0.458, LIME)
    trim(m, x, 13.011, 1.844, 0.121, 0.49, LIME)
    trim(m, x, 13.124, 1.898, 0.093, 0.522)
    trim(m, x, 9.71, 1.239, 0.351, 0.465, SLATE)


def bay(m, x, w):
    # Shallow projection to keep the existing driving route clear.
    m.box(x, -0.185, 9.336, w, 0.398, 3.596, PLASTER, "paint")
    lights(m, x, 0.446, 10.866, w - 0.104, 1.886, 3, 1, PALE)
    trim(m, x, 11.982, w, 0.072, 0.538)
    trim(m, x, 10.739, w + 0.126, 0.124, 0.537)
    trim(m, x, 12.824, w + 0.181, 0.142, 0.582)
    trim(m, x, 12.959, w + 0.243, 0.104, 0.622, SLATE)


def casement(m, x, width, ornate):
    sash(m, x, 13.628, width, 2.048, 0.121, 2 if width < 1.2 else 4, 2)
    trim(m, x, 15.741, width + 0.203, 0.126, 0.196, PALE)
    if ornate:
        for s in [-1, 1]:
            trim(m, x + s * (width / 2 + 0.104), 13.51, 0.116, 2.33, 0.174, PALE)
            u = x + s * (width / 2 + 0.146)
            rod(m, (u, -0.142, 13.688), (u, -0.232, 13.688), 0.107, LIME, 9)


def attic(m, x, w):
    m.box(x, 1.014, 16.461, w, 1.178, 2.336, WOOD, "tile")
    m.angles.append((0, 0, 0.425))
    sash(m, x, 16.934, w - 0.282, 1.67, 0.053, 3, 1)
    m.angles.pop()
    m.box(x, 1.08, 18.664, w + 0.181, 1.562, 0.189, PALE, "paint")
    m.box(x, 1.08, 18.826, w + 0.212, 1.59, 0.086, SLATE, "tile")


def terrace(m, key, p, w):
    eave = 16.961
    z = 19.676 if key == END else 19.36
    c = STOCK if key == BUFF else PLASTER
    role = "brick" if key == BUFF else "paint"
    zone(m, p, (-0.3, -0.01, 8.43, 8.277), 8.84, eave, z, c, role, axis=1)
    zone(
        m,
        p,
        (-0.3, 8.277, 8.43, 13.1),
        8.83,
        15.743 if key != END else 17.05,
        16.048 if key != END else 17.51,
        c,
        role,
        axis=1,
    )
    for h, d, b in [
        (16.379, 0.099, 0.237),
        (16.654, 0.161, 0.252),
        (16.802, 0.113, 0.313),
    ]:
        trim(m, w / 2, h, w, b, d, LINTEL if key == BUFF else PALE)
    trim(m, w / 2, 9.56, w, 0.672, 0.093, LIME)
    rod(m, (0.098, -0.14, 9.42), (0.098, -0.14, 16.601), 0.047, INK, 8)
    if key == BUFF:
        # Two storeys of yellow stock brick and pale keyed stone dressings.
        x = w * 0.497
        m.box(x, -0.195, 9.294, w - 0.33, 0.438, 7.211, STOCK, "brick")
        for h in [10.838, 13.744]:
            for off in [-0.56, 0.56]:
                sash(m, x + off, h, 0.83, 1.813, 0.491, 1, 2, LINTEL)
                trim(m, x + off, h + 1.813, 1.092, 0.332, 0.554, LINTEL)
            trim(m, x, h - 0.19, 2.581, 0.162, 0.587, LINTEL)
        trim(m, x, 13.101, w - 0.204, 0.221, 0.609, LEAD)
        trim(m, x, 16.299, w - 0.102, 0.278, 0.59, LINTEL)
        trim(m, x, 16.57, w - 0.012, 0.12, 0.635, LEAD)
        _a, b = list(plans()[key])[1:3]
        frame(m, (w, 0), (w - 2.207, 12.435))
        for x in [-4.63, -1.579, 1.713, 4.47]:
            for h in [10.888, 13.881]:
                sash(m, x, h, 0.946, 1.683, 0.114, 2, 2, LIME)
                trim(m, x, h + 1.741, 1.103, 0.266, 0.21, LINTEL)
        m.angles.pop()
        attic(m, 1.68, 2.242)
    elif key == WHITE:
        portal(m, 0.925)
        bay(m, 3.043, 2.174)
        casement(m, 1.107, 0.752, False)
        casement(m, 3.236, 1.607, False)
        attic(m, 2.781, 2.207)
    elif key == NORTH:
        bay(m, 1.042, 1.784)
        portal(m, w / 2)
        bay(m, w - 1.043, 1.784)
        for x in [1.034, w - 1.04]:
            casement(m, x, 0.852, True)
        sash(m, w / 2, 13.611, 0.684, 1.821, 0.12, 2, 2)
        rounded(m, w / 2, 15.433, 0.684, 0.414, 0.158, PALE)
        attic(m, 1.482, 2.093)
        attic(m, w - 1.29, 1.89)
    else:
        portal(m, 4.169)
        for x in [1.952, w - 1.906]:
            bay(m, x, 2.374)
        for x in [1.119, 2.966, 5.419, 7.029]:
            casement(m, x, 0.919, True)
        for x in [1.964, w - 1.751]:
            attic(m, x, 2.274)
        trim(m, w / 2, 13.151, w, 0.099, 0.171, LIME)
        rod(m, (w - 0.096, -0.139, 9.731), (w - 0.096, -0.139, 16.452), 0.053, INK, 8)


def lantern(m, x, z):
    # Tapered four-sided black framed lantern on a wall bracket.
    rod(m, (x, 0, z), (x, -0.588, z), 0.032, INK)
    rod(m, (x, -0.022, z - 0.353), (x, -0.374, z), 0.033, INK)
    pts = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]
    for a, b in pairwise(pts):
        ax, ay = a
        bx, by = b
        lo = (x + ax * 0.114, -0.584 + ay * 0.114, z)
        hi = (x + ax * 0.197, -0.584 + ay * 0.197, z + 0.457)
        top = (x + bx * 0.197, -0.584 + by * 0.197, z + 0.457)
        m.poly(
            [lo, (x + bx * 0.114, -0.584 + by * 0.114, z), top, hi],
            (155, 165, 158),
            "glass",
        )
        rod(m, lo, hi, 0.017, INK)
        m.poly([hi, top, (x, -0.584, z + 0.617)], INK, "paint")
    rod(m, (x, -0.584, z + 0.591), (x, -0.584, z + 0.732), 0.035, INK)


def planter(m, x, z, w):
    m.box(x, -0.177, z - 1.112, w, 0.373, 1.729, RED, "brick")
    m.box(x, -0.186, z + 0.602, w + 0.066, 0.399, 0.096, (110, 68, 54), "brick")
    m.box(x, -0.195, z + 0.68, w - 0.102, 0.301, 0.071, LEAD, "plain")
    for j, u in enumerate(np.linspace(x - w * 0.421, x + w * 0.421, 15)):
        for s in [-1, 1]:
            pt = (u + s * 0.056, -0.192 + s * 0.107, z + 0.854 + 0.032 * (j % 3))
            rod(
                m,
                (u, -0.183, z + 0.697),
                pt,
                0.066,
                (67 + 8 * (j % 4), 93 + 6 * (j % 5), 42),
                5,
                "plain",
            )
            if j % 3 == 0:
                rod(
                    m,
                    pt,
                    (pt[0], pt[1], pt[2] + 0.092),
                    0.058,
                    (163, 87 + 20 * (j % 5), 131),
                    6,
                    "plain",
                )


def houses(m, key, p, w):
    six = key == SIX
    z = {SIX: 10.407, THREE: 10.475, TWO: 10.532, ONE: 10.577}[key]
    depth = 8.75 if six else 6.759
    eave = 16.512 if six else 16.193
    zone(
        m,
        p,
        (-0.17, -0.01, 7.18, depth),
        9.292,
        eave,
        18.633 if six else 17.899,
        RED,
        axis=1,
    )
    if not six:
        zone(m, p, (-0.17, depth, 7.18, 9.921), 9.292, 12.55, 13.16, RED, axis=1)
    trim(m, w / 2, eave - 0.144, w, 0.154, 0.217, INK)
    for x in [0.156, w - 0.136]:
        rod(m, (x, -0.102, z - 0.54), (x, -0.102, eave), 0.047, INK, 8)
    if six:
        trim(m, w / 2, z + 2.7, w - 0.229, 2.923, 0.08, PLASTER)
        for x in [2.341, 3.699, 4.48]:
            sash(m, x, z + 3.592, 0.527, 1.693, 0.092, 1, 2, INK)
        trim(m, 0.993, z - 0.35, 1.066, 2.633, 0.155, INK)
        trim(m, 1.332, z + 0.364, 0.134, 1.651, 0.201, (129, 112, 56))
        sash(m, 3.57, z + 0.869, 1.321, 1.245, 0.113, 2, 2, INK)
        lantern(m, 1.992, z + 2.54)
        return
    trim(m, w * 0.485, z + 2.739, w * 0.932, 2.732, 0.059, PALE)
    for x in [1.456, 2.456, 4.581]:
        lights(m, x, 0.137, z + 3.284, 0.637, 1.69, 1, 1, WOOD)
    # Dark timber panels and staggered upper return at the garden entrance.
    x = w - 1.296
    m.box(x, -0.171, z + 2.529, 2.044, 0.403, 2.896, WOOD, "paint")
    for j in range(19):
        trim(
            m,
            x,
            z + 2.596 + j * 0.147,
            2.029,
            0.122,
            0.402,
            (105 + 4 * (j % 4), 69, 51),
        )
    lights(m, x, 0.421, z + 3.109, 1.271, 1.832, 2, 1, INK)
    trim(m, x, z + 2.501, 2.166, 0.137, 0.491, INK)
    trim(m, x - 0.87, z - 0.406, 0.228, 3.074, 0.344, RED)
    trim(m, x + 0.87, z - 0.406, 0.228, 3.074, 0.344, RED)
    trim(m, x, z - 0.327, 1.324, 2.611, 0.113, INK)
    trim(m, x + 0.33, z + 0.342, 0.257, 1.636, 0.144, (112, 94, 66))
    trim(m, x - 0.28, z + 0.937, 0.38, 0.061, 0.174, LINTEL)
    for u in [1.39, 2.391, 3.312]:
        sash(m, u, z + 0.987, 0.497, 1.011, 0.081, 1, 1, WOOD)
    planter(m, 2.531, z, 3.284)
    lantern(m, 3.83, z + 2.697)
    if key == ONE:
        w = frame(m, (6.57, 0), (6.61, 7.74))
        sash(m, 0, z + 3.1, 1.99, 1.58, 0.168, 2, 1, INK)
        trim(m, 0, z + 2.685, w - 0.364, 0.29, 0.176, WOOD)
        rail_start = -w / 2 + 0.086
        for x in np.linspace(rail_start, rail_start + 1.75, 11):
            m.box(x, -0.209, z - 0.353, 0.029, 0.029, 1.207, INK, "paint")
        m.box(rail_start + 0.875, -0.208, z + 0.816, 1.814, 0.045, 0.053, INK, "paint")
        m.angles.pop()


def range_face(m, p, w):
    zone(m, p, (-0.08, -0.014, 26.811, 5.391), 9.252, 16.557, 18.811, RED, axis=1)
    zone(m, p, (-0.08, 5.391, 26.811, 10.257), 9.264, 16.26, 17.581, RED, axis=1)
    zone(m, p, (-0.08, 10.257, 26.811, 13.173), 9.252, 11.241, 12.189, RED, axis=1)
    trim(m, w / 2, 9.428, w, 1.432, 0.093, LIME)
    trim(m, w / 2, 16.344, w, 0.183, 0.252, WOOD)
    for x in [0.178, 7.713, 16.481, w - 0.211]:
        rod(m, (x, -0.146, 9.583), (x, -0.146, 16.437), 0.063, INK, 8)
    for x in [2.229, 4.951, 9.429, 11.551, 13.691, 18.016, 20.139, 22.282, 24.398]:
        for z in [11.613, 14.287]:
            lights(m, x, 0.127, z, 0.911, 1.589, 2, 1, WOOD)
            for s in [-1, 1]:
                m.box(x + s * 0.596, -0.107, z, 0.226, 0.319, 1.62, RED, "brick")
                m.box(
                    x + s * 0.596,
                    -0.113,
                    z + 1.619,
                    0.261,
                    0.326,
                    0.123,
                    LINTEL,
                    "ashlar",
                )
            trim(m, x, z - 0.121, 1.447, 0.132, 0.29, LIME)
    x = 6.541
    trim(m, x, 10.106, 1.64, 2.747, 0.128, INK)
    for s in [-1, 1]:
        trim(m, x + s * 0.818, 9.908, 0.2, 3.113, 0.348, LINTEL)
    trim(m, x, 12.982, 1.951, 0.282, 0.374, LINTEL)
    sash(m, x, 14.216, 0.711, 1.422, 0.118, 1, 2, WOOD)


def corner(m, w):
    # Only the exposed street side is supported by the pub oblique.
    trim(m, w / 2, 8.828, w, 9.844, 0.163, PLASTER)
    trim(m, w / 2, 8.72, w, 4.244, 0.224, RED)
    for x in [1.44, 5.513]:
        for z in [10.862, 13.739, 16.485]:
            sash(m, x, z, 1.744, 1.592, 0.267, 3, 1, WOOD)
    for z in [13.152, 15.953]:
        m.box(2.049, -0.194, z, 2.979, 0.605, 2.704, WOOD, "paint")
        for j in range(6):
            trim(m, 2.049, z + j * 0.172, 2.958, 0.155, 0.539, (143, 79 + 2 * j, 54))
        lights(m, 2.049, 0.539, z + 1.047, 2.77, 1.474, 3, 1, INK)
    # Glazed bay with a hanging tile skirt seen down Cement Terrace.
    for z in [13.15, 15.953]:
        m.box(0.438, 0.387, z, 1.678, 1.689, 2.638, WOOD, "paint")
        for j in range(6):
            trim(m, 0.441, z + j * 0.17, 1.668, 0.151, 0.492, TILE)
        lights(m, 0.444, 0.507, z + 1.039, 1.431, 1.461, 2, 1, INK)
        trim(m, 0.445, z + 2.53, 1.767, 0.114, 0.614, WOOD)
    trim(m, w / 2, 18.598, w, 0.21, 0.31, INK)
    rod(m, (w - 0.19, -0.277, 9.709), (w - 0.19, -0.277, 18.73), 0.061, INK, 8)
    m.angles.append((-math.pi / 2, 0, 8.457))
    trim(m, 4.218, 8.83, 8.42, 9.843, 0.097, PLASTER)
    trim(m, 4.218, 8.77, 8.42, 4.127, 0.194, RED)
    trim(m, 4.218, 18.589, 8.429, 0.216, 0.249, INK)
    for z in [13.15, 15.953]:
        for j in range(6):
            trim(m, 8.07, z + j * 0.17, 1.669, 0.151, 0.446, TILE)
        lights(m, 8.067, 0.458, z + 1.037, 1.452, 1.472, 2, 1, INK)
        trim(m, 8.067, z + 2.527, 1.764, 0.128, 0.493, WOOD)
    rod(m, (0.198, -0.237, 9.478), (0.198, -0.237, 18.68), 0.057, INK, 8)
    m.angles.pop()


def wall_lamp(m, x, y, sign):
    # Posts stand inside the solid wall strip. Only the neck projects
    # above the carriageway. The narrow plaque is unreadable in the image.
    rod(m, (x, y, 8.46), (x, y, 13.486), 0.059, INK, 9)
    for z, r, h in [
        (9.73, 0.179, 0.84),
        (10.49, 0.117, 0.31),
        (10.78, 0.157, 0.103),
        (12.36, 0.082, 0.179),
        (13.18, 0.096, 0.242),
    ]:
        rod(m, (x, y, z), (x, y, z + h), r, INK, 10)
    arc = [
        (
            x + 0.103 * (1 - math.cos(a)),
            y + 0.481 * (1 - math.cos(a)),
            13.486 + 0.465 * math.sin(a),
        )
        for a in np.linspace(0, math.pi, 17)
    ]
    for a, b in pairwise(arc):
        rod(m, a, b, 0.031, INK, 6)
    u, v, z = arc[-1]
    for h, r, c in [
        (0, 0.094, INK),
        (-0.081, 0.175, INK),
        (-0.164, 0.219, INK),
        (-0.238, 0.241, INK),
        (-0.276, 0.193, LIME),
    ]:
        rod(m, (u, v, z + h), (u, v, z + h + 0.082), r, c, 10)
    if sign:
        m.box(x + 0.079, y, 12.225, 0.047, 0.616, 0.18, INK, "paint")
        m.box(x + 0.105, y, 12.352, 0.019, 0.502, 0.013, LIME, "paint")


def build(m, key):
    if key == BUFF:
        wall_lamp(m, -1114.25, 635.25, False)
    if key == WHITE:
        wall_lamp(m, -1112.25, 655.25, True)
    q = plans()[key]
    i = 4 if key in (SIX, CORNER) else 1 if key in MAD else 0
    a, b = q[i : i + 2]
    u = b - a
    w = np.linalg.norm(u)
    u /= w
    p = sh.Polygon((q - a) @ np.stack([u, [-u[1], u[0]]]).T)
    m.angles.append((math.atan2(u[1], u[0]), *a))
    if key in FOREST:
        terrace(m, key, p, w)
    elif key in MAD:
        houses(m, key, p, w)
    elif key == RANGE:
        range_face(m, p, w)
    else:
        corner(m, w)
    m.angles.pop()
