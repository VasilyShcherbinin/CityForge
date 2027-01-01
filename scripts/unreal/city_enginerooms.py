"""Three connected bays north of the former depot and the M workshop.
Register the unindexed third bay as context only. See enginerooms.json.
"""

import json
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_willments import shutter
from precinct_north import frame, logo
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/enginerooms.json").read_bytes())
KEYS = REPLACE = set(STUDY)
BLACK = (33, 34, 36)
TRIM = (114, 117, 119)
PANEL = (159, 162, 161)
FROST = (183, 189, 184)
GLASS = (68, 79, 81)
WHITE = (214, 213, 207)
BRICK = (137, 112, 85)
STEEL = (87, 94, 94)


@lru_cache(maxsize=1)
def rings():
    d = json.loads(REPORT.read_bytes())
    return {
        v["id"]: v["outline"][0]
        for v in d["extension"] + d["buildings"]
        if v["id"] in KEYS
    }


def front(m, a, b, mode):
    w = frame(m, a, b)
    box = m.box
    top = 9.318 if mode == "motor" else 8.927
    bay = w / 10
    box(0, -0.096, 2.74, w, 0.221, top - 2.74, PANEL, "paint")
    for j in range(10):
        x = bay * (j - 4.5)
        box(
            x,
            -0.219,
            6.865,
            bay - 0.078,
            0.056,
            1.381,
            FROST if mode == "club" else (136, 146, 148),
            "glass",
        )
        box(x, -0.225, 6.358, bay - 0.075, 0.054, 0.45, FROST, "glass")
        box(x - bay * 0.5, -0.238, 5.947, 0.065, 0.087, top - 5.953, TRIM, "paint")
    box(0, -0.244, top - 0.052, w + 0.068, 0.171, 0.095, STEEL)
    for j in [-1, 1]:
        box(
            j * (w / 2 - 0.088),
            -0.233,
            2.776,
            0.176,
            0.313,
            top - 2.701,
            BRICK,
            "brick",
        )
        box(j * (w / 2 - 0.108), -0.422, 8.31, 0.386, 0.159, 0.218, BLACK)
        box(j * (w / 2 - 0.108), -0.527, 8.336, 0.318, 0.079, 0.149, WHITE)
    if mode == "club":
        box(0, -0.258, 2.97, w - 0.27, 0.192, 3.287, BLACK, "paint")
        box(-3.617, -0.385, 2.953, 4.28, 0.152, 2.953, (25, 25, 27))
        for i in range(19):
            box(-3.617, -0.489, 3.337 + i * 0.131, 4.23, 0.059, 0.056, (47, 47, 49))
        logo(m, "EngineRooms", -3.63, 0.539, 6.569, 4.296, 1.097, WHITE, BLACK)
        for i, c in enumerate(
            [
                (112, 59, 48),
                (128, 155, 102),
                (54, 111, 144),
                (131, 77, 84),
                (98, 97, 86),
            ]
        ):
            x = -0.93 + i * 1.252
            box(x, -0.393, 4.501, 0.829, 0.121, 1.09, (191, 189, 179))
            box(x, -0.462, 4.563, 0.726, 0.046, 0.981, c, "paint")
            for k in range(3):
                box(x, -0.492, 4.761 + k * 0.232, 0.54, 0.025, 0.042, WHITE, "paint")
        box(5.141, -0.378, 2.986, 1.227, 0.083, 2.824, (19, 20, 21))
        box(4.678, -0.441, 4.794, 0.376, 0.092, 0.216, (124, 152, 160))
        box(4.629, -0.492, 4.818, 0.167, 0.063, 0.121, (189, 182, 159))
    elif mode == "office":
        box(0, -0.19, 5.777, w - 0.49, 0.318, 0.854, (165, 159, 143), "paint")
        box(-2.134, -0.224, 3.091, 7.123, 0.21, 2.537, GLASS, "glass")
        for x in np.linspace(-5.714, 1.391, 6):
            box(x, -0.365, 2.946, 0.089, 0.123, 2.726, STEEL)
        box(-1.913, -0.391, 3.005, 0.337, 0.318, 2.777, WHITE)
        box(3.446, -0.211, 4.846, 3.996, 0.158, 0.661, BLACK, "glass")
    else:
        box(0, -0.236, 5.713, w - 0.413, 0.196, 0.624, (54, 52, 57), "paint")
        shutter(m, -3.273, 3.2, 4.29, 2.257)
        shutter(m, 2.163, 3.214, 4.293, 2.264)
    m.angles.pop()


def row(m, q, mode):
    p = sh.Polygon(q)
    # The north office band is higher and flat. Warehouses behind it
    # each have a separate shallow ridge running down their length.
    strip = p.intersection(sh.box(23, -8.552, 69, 2))
    top = 9.326 if mode == "motor" else 8.913
    prism(m, strip, 2.364, top, PANEL, roof=STEEL)
    body = p.difference(strip)
    peak = {"club": 46.59, "office": 58.711, "motor": 34.436}[mode]
    prism(m, body, 2.326, 9.117, PANEL, "paint", 0, peak, 0.319, TRIM)
    front(m, q[0], q[1], mode)
    frame(m, q[2], q[3])
    shutter(m, -1.788, 3.239, 4.177, 3.433)
    m.angles.pop()


def workshop(m, q):
    shape = sh.Polygon(q)
    for x0, x1, ridge in [(39.62, 51.959, 45.958), (51.959, 66, 58.113)]:
        p = shape.intersection(sh.box(x0, -88, x1, -56))
        prism(m, p, 2.256, 9.36, PANEL, "paint", 0, ridge, 0.324, STEEL)
    prism(
        m,
        shape.intersection(sh.box(21, -88, 39.62, -56)),
        2.294,
        9.661,
        TRIM,
        roof=STEEL,
    )
    frame(m, q[-2], q[0])
    for x in [-6.679, 5.874]:
        shutter(m, x, 3.393, 4.536, 3.384)
    m.angles.pop()


def build(scene, key):
    from special_sites import Site

    angle = math.radians(31.5)
    origin = (-1535.0, 615.0)
    c, s = math.cos(angle), math.sin(angle)

    def local(p):
        return (np.asarray(p) - origin) @ np.array([[c, -s], [s, c]])

    q = local(rings()[key])
    m = Site(*origin, 0, angle)
    n = STUDY[key]["record"]
    if n == 2762:
        row(m, q, "club")
        row(m, local(STUDY[key]["additional_solid_rings"][0]), "office")
    elif n == 2748:
        row(m, q, "motor")
    else:
        workshop(m, q)
    for role, parts in m.parts.items():
        scene.parts[role].extend(parts)
