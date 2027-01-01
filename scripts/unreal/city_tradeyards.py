"""Roof sections and loading yards on the west side of West Quay Road.

The unphotographed elevations in this group are provisional. Each roof is
cut on its own observed axis in local metres. Heights are ODN, not AGL.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_oceanhouse import BRICK, GREY, ROOF, SHEET, SOOT, WHITE, window
from city_westplots import roof
from city_willments import shutter
from precinct_north import frame, rod
from special_sites import Site
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/tradeyards.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache(maxsize=1)
def outlines():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r["outline"][0]
        for r in data["extension"] + data["buildings"]
        if r["id"] in KEYS
    }


def shell(m, p, n):
    def cut(x=-50, y=-50, r=50, t=50):
        return p.intersection(sh.box(x, y, r, t))

    def span(part, peak, axis=1, ridge=None, slope=0, tone=SHEET):
        prism(
            m,
            part,
            2.015,
            peak,
            tone,
            "brick" if tone == BRICK else "paint",
            axis,
            ridge,
            slope,
            ROOF,
        )

    if n == 2448:
        # A tall pitched shed, an open apron and a low strip against the
        # chamfer. Keep the survey points over the apron in the audit.
        span(cut(x=-0.165), 11.521, 0, 8.747, 0.258)
        span(cut(r=-11.475), 6.476, 0, -13.042, 0.192, BRICK)
    elif n == 2497:
        span(cut(t=5.964), 11.618, 1, -2.741, 0.391)
        span(cut(y=5.964), 10.654, 0, 11.371, 0.203, BRICK)
    elif n == 2622:
        span(cut(t=-8.111), 9.473, 1, -13.631, 0.412)
        span(cut(y=-8.111, t=2.448), 9.552, 1, -2.637, 0.409)
        span(cut(y=2.448, t=10.436), 7.768, 1, 5.313, 0.314, BRICK)
    elif n == 2707:
        span(cut(y=-4.013), 9.661, 1, 2.596, 0.391, BRICK)
        span(cut(t=-4.013), 8.535, tone=BRICK)
    elif n == 2720:
        roof(m, p, 2.397, lambda x, y: 6.457 + 0.121 * y, BRICK, ROOF, "brick")
    elif n == 2765:
        span(cut(t=0.054), 10.653, 1, -7.285, 0.411)
        span(cut(y=0.054), 10.669, 1, 6.947, 0.409)
    elif n == 2769:
        span(cut(t=3.944), 7.648, tone=BRICK)
        m.box(0, 3.433, 6.956, 15.819, 2.688, 0.217, GREY)
        for x in [-7.417, -0.087, 7.378]:
            rod(m, (x, 4.406, 3.187), (x, 4.406, 7.152), 0.111, SOOT)
    elif n == 2887:
        span(cut(t=-0.31), 12.537, 1, -8.966, 0.403)
        span(cut(y=-0.31, r=15.641), 12.351, 1, 6.941, 0.387)
        span(cut(y=-0.31, x=15.641), 9.947, tone=BRICK)
    elif n == 2909:
        # Barrel in transverse sections rather than a gable.
        cuts = np.linspace(-11.721, 11.721, 23)

        def arc(x, y):
            return 11.856 - 0.0126 * (y - 0.864) ** 2

        for a, b in pairwise(cuts):
            roof(m, cut(y=a, t=b), 2.215, arc, SHEET, GREY)
        for x in np.arange(-17, 18, 5.914):
            for a, b in pairwise(cuts[1:-1]):
                rod(
                    m,
                    (x, a, arc(x, a) + 0.031),
                    (x, b, arc(x, b) + 0.031),
                    0.046,
                    SOOT,
                    5,
                )
    elif n == 2992:
        span(cut(t=0.109), 11.358, 1, -7.808, 0.389)
        span(cut(y=0.109), 11.352, 1, 7.524, 0.387)
    elif n == 3018:
        span(cut(r=-7.084), 9.942)
        span(cut(x=-7.084, t=-14.41), 8.701, tone=BRICK)
        span(cut(x=-7.084, y=-14.41, t=6.033), 12.694, 1, -4.195, 0.191)
        span(cut(x=-7.084, y=6.033), 9.244, tone=BRICK)
    elif n == 3125:
        span(cut(y=-4.237), 11.676, 1, 3.622, 0.394)
        span(cut(x=-1.086, t=-4.237), 11.613, tone=BRICK)
        roof(
            m,
            cut(r=-1.086, t=-4.237),
            2.286,
            lambda x, y: 8.942 + 0.148 * y,
            SHEET,
            GREY,
        )
    else:
        raise KeyError(n)


def front(m, q, s):
    n = s["record"]
    z = s["floor"]
    f = s["front"]
    w = frame(m, q[f], q[f + 1])
    if n in (2720, 2769):
        m.box(-1.887, -0.139, z - 0.386, 1.351, 0.336, 2.709, SOOT)
        m.box(-1.891, -0.329, z + 0.677, 0.096, 0.127, 0.427, GREY)
        for j in range(2):
            window(m, 0.146 + j * 1.547, z + 0.961, 1.227, 1.046)
    else:
        for x, width, h in s["shutters"]:
            shutter(m, x, z, width, h)
            for j in [-1, 1]:
                m.box(
                    x + j * (width * 0.5 + 0.286),
                    -0.198,
                    z - 0.32,
                    0.179,
                    0.417,
                    h + 0.721,
                    SOOT,
                )
        for x, count, height in s["lights"]:
            for j in range(count):
                u = x + (j + 0.5 - count * 0.5) * 1.386
                window(m, u, z + height, 1.212, 1.051)
                m.box(u, -0.272, z + height + 0.824, 1.237, 0.074, 0.047, WHITE)
        if n in (2765, 2909, 3018, 3125):
            for x in np.arange(-w * 0.5 + 0.399, w * 0.5 - 0.223, 2.224):
                m.box(x, -0.106, z + 3.591, 0.081, 0.227, 1.894, GREY)
            for x in (-w / 2 + 0.142, w / 2 - 0.142):
                rod(m, (x, -0.216, z - 0.106), (x, -0.216, z + 5.532), 0.094, SOOT)
    m.angles.pop()


def build(scene, key):
    s = STUDY[key]
    x, y, a = s["axes"]
    c, u = math.cos(a), math.sin(a)
    q = (np.asarray(outlines()[key]) - [x, y]) @ np.array([[c, -u], [u, c]])
    m = Site(x, y, 0, a)
    shell(m, sh.Polygon(q), s["record"])
    front(m, q, s)
    for role, parts in m.parts.items():
        scene.parts[role].extend(parts)
