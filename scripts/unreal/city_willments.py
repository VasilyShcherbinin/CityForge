"""Willments and Spitfire Quay, in survey metres above Ordnance Datum.

The two silver buildings face the rail side. Lower wings on the older
waterside sheds are separate volumes instead of extensions of the ridge.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from port_harbour import opening
from precinct_north import frame
from special_sites import Site
from west_gate import prism

REG = json.loads(Path("studies/city-pass/willments.json").read_bytes())
KEYS = REPLACE = set(REG)
SILVER = (181, 189, 193)
GREY = (108, 111, 109)
LIGHT = (191, 196, 188)
PALE = (203, 204, 193)
BLACK = (47, 50, 52)
BLUE = (48, 124, 158)
GLASS = (51, 69, 77)
IRON = (89, 91, 94)
OLIVE = (94, 100, 86)
BRICK = (128, 93, 78)


@lru_cache(maxsize=1)
def plans():
    data = json.loads(REPORT.read_bytes())
    return {
        v["id"]: v["outline"][0]
        for v in data["extension"] + data["buildings"]
        if v["id"] in KEYS
    }


def shutter(m, x, z, w, h):
    m.box(x, -0.152, z - 0.317, w + 0.263, 0.346, h + 0.461, BLACK)
    m.box(x, -0.364, z - 0.237, w, 0.127, h + 0.212, GREY, "paint")
    for u in np.arange(0.14, h, 0.156):
        m.box(x, -0.439, z + u, w, 0.031, 0.017, IRON)
    m.box(x, -0.227, z + h + 0.724, 0.511, 0.481, 0.166, BLACK)
    m.box(x, -0.489, z + h + 0.754, 0.427, 0.059, 0.106, PALE)


def folded(m, length, z, top):
    m.box(0, -0.064, z - 0.413, length, 0.151, top - z + 0.414, SILVER, "paint")
    for t in np.arange(z + 0.121, top, 0.224):
        m.box(0, -0.159, t, length, 0.068, 0.043, LIGHT, "paint")
    m.box(0, -0.132, top, length + 0.246, 0.264, 0.201, IRON)
    for x in [-length * 0.5, length * 0.5]:
        m.box(x, -0.111, z - 0.328, 0.164, 0.214, top - z + 0.417, IRON)


def silver(m, q, n):
    alpha = n == 3719
    top = 10.841 if alpha else 11.574
    z = 3.416 if alpha else 3.61
    prism(
        m,
        sh.Polygon(q),
        1.58,
        top,
        SILVER,
        "paint",
        1,
        0.25 if alpha else 0.112,
        0.102 if alpha else 0.163,
        GREY,
    )
    # Narrow skylights on the shallow slopes. The larger later building
    # has a dark panel grid toward its north-east end.
    for s in (-1, 1):
        for x in np.arange(-19 if alpha else -27, 23 if alpha else 30, 5.812):
            if not alpha and s < 0 and 6 < x < 23:
                continue

            def z_at(y, top=top, alpha=alpha):
                return (
                    top
                    - abs(y - (0.25 if alpha else 0.112)) * (0.102 if alpha else 0.163)
                    + 0.063
                )

            m.poly(
                [
                    (x + i, s * y, z_at(s * y))
                    for i, y in [
                        (-s * 0.31, 1.38),
                        (s * 0.31, 1.38),
                        (s * 0.31, 5.614),
                        (-s * 0.31, 5.614),
                    ]
                ],
                IRON,
                "paint",
            )
    if not alpha:
        for x in np.arange(7.211, 21.3, 1.027):
            for y in [-6.374, -4.638, -2.902]:
                m.poly(
                    [
                        (x + i, y + j, top + (y + j - 0.112) * 0.163 + 0.121)
                        for i, j in ((0, 0), (0.969, 0), (0.969, 1.674), (0, 1.674))
                    ],
                    GLASS,
                    "paint",
                )
    for a, b in pairwise(q):
        w = frame(m, a, b)
        folded(m, w, z, top + 0.096)
        x, y = (a + b) * 0.5
        if abs(x) > 16:
            if alpha and x > 0:
                opening(m, 0, 0.222, 8.164, w * 0.834, 0.929, 10, 1, IRON, GLASS)
                opening(m, 1.272, 0.215, 4.934, 3.998, 1.079, 4, 1, IRON, GLASS)
                m.box(0.777, -0.424, 6.184, 0.744, 0.599, 0.584, IRON)
                m.box(0.777, -0.771, 6.23, 0.651, 0.113, 0.482, LIGHT)
        elif y < 0 and alpha:
            for u in (-7.924, -3.168):
                shutter(m, u, z, 3.965, 4.928)
            for u in (-20.84, -11.204, 0.155, 13.747, 21.33):
                m.box(u, -0.281, z - 0.275, 1.121, 0.246, 2.552, BLUE, "paint")
                m.box(u + 0.355, -0.427, z + 0.951, 0.177, 0.072, 0.041, IRON)
            for u in (-16.084, 4.424, 14.421, 22.124):
                opening(
                    m,
                    u,
                    0.262,
                    z + 4.622,
                    5.904 if u < 20 else 2.967,
                    0.875,
                    5 if u < 20 else 3,
                    1,
                    IRON,
                    GLASS,
                )
        elif y < 0:
            # The first two doors and glazed entrance can be seen together
            # from the turning bay. Other entrances are inferred continuations.
            for u in [-26.638, -4.252, 17.113]:
                opening(m, u, 0.261, z + 0.16, 2.788, 5.303, 2, 3, IRON, GLASS)
                m.box(u - 1.994, -0.357, z + 2.66, 0.445, 0.19, 0.346, BLACK)
                for k in (5.744, 11.021):
                    shutter(m, u + k, z, 4.197, 5.427)
        elif alpha:
            shutter(m, -12.12, z, 4.221, 5.011)
            for u in (-4.547, 5.384, 15.326):
                opening(m, u, 0.231, 8.265, 5.084, 0.907, 5, 1, IRON, GLASS)
        else:
            for u in (-19.27, -5.731, 9.612, 24.348):
                opening(m, u, 0.202, 8.114, 4.879, 0.916, 5, 1, IRON, GLASS)
        m.angles.pop()


def riverside(m, p):
    # Three low shoulders on the yard side of the older shed.
    main = p.intersection(sh.box(-44, -17.693, 44, 25))
    prism(m, main, 1.684, 10.532, IRON, "paint", 1, -2.117, 0.103, GREY)
    for x in np.arange(-40, 42, 4.342):
        for y0, y1 in [(-15, -10), (-8, -4.4), (0.234, 4.52), (7.21, 11.32)]:
            m.poly(
                [
                    (x + i, y, 10.603 - abs(y + 2.117) * 0.103)
                    for i, y in [(-0.481, y0), (0.481, y0), (0.481, y1), (-0.481, y1)]
                ],
                LIGHT,
                "paint",
            )
    for i in sh.get_parts(p.difference(main)):
        if i.area < 2:
            continue
        prism(m, i, 1.719, 6.037, BRICK, "brick", roof=GREY)
    for x in np.arange(-42, 42, 1.978):
        m.box(x, -17.749, 6.011, 0.086, 0.17, 2.694, IRON)
    for x in (-39.966, -9.46, 14.922, 38.219):
        m.angles.append((0, x, -17.713))
        shutter(m, 0, 3.197, 4.044, 4.683)
        m.angles.pop()
    for x, w in ((-24.392, 24.11), (2.635, 18.03), (25.92, 15.504)):
        m.angles.append((0, x, -23.626))
        m.box(0, -0.133, 5.904, w + 0.103, 0.281, 0.189, LIGHT)
        for j in range(int((w - 4) / 2.056)):
            opening(
                m, 2.737 - w * 0.5 + 2.003 * j, 0.14, 4.134, 1.16, 1.163, 1, 2, LIGHT
            )
        m.box(w / 2 - 1.536, -0.149, 2.919, 1.292, 0.236, 2.44, IRON)
        m.angles.pop()
    m.angles.append((math.pi, -29.071, 23.665))
    for x in (-6.09, 5.91):
        shutter(m, x, 3.132, 7.471, 3.74)
    m.angles.pop()


def small(m, q, n, z, spec):
    p = sh.Polygon(q)
    axis, ridge, top, rise = spec["profile"]
    body = p
    color = (
        OLIVE if n in (3847, 3977, 3863) else GREY if n in (3866, 3895, 3647) else LIGHT
    )
    tone = IRON if n not in (3847, 3710, 3863) else GREY
    if n == 3863:
        body = p.intersection(sh.box(-17, -0.181, 17, 9))
        prism(
            m, p.difference(body), 1.364, 7.643, GREY, "paint", 1, -3.862, 0.35, OLIVE
        )
    if n == 4143:
        cover = p.intersection(sh.box(-22, -12.747, 22, 11.747))
        body = cover.intersection(sh.box(-22, -15, 0, 13))
        prism(
            m,
            cover.difference(body),
            1.521,
            9.781,
            GREY,
            "paint",
            0,
            9.389,
            0.116,
            GREY,
        )
        for wing in sh.get_parts(p.difference(cover)):
            if wing.area > 0.2:
                prism(m, wing, 1.695, 5.867, BRICK, "brick", roof=IRON)
        m.angles.append((0, 0, -19.364))
        for x in (-11.226, -9.297, -7.368, -5.439, 1.421, 3.35, 5.279, 7.208):
            opening(m, x, 0.156, 4.077, 1.108, 1.347, 1, 2)
        shutter(m, -1.745, 3.152, 3.615, 2.487)
        m.angles.pop()
    if n in (4182, 4334, 4550):
        lo, hi = {
            4182: (-9.91, 9.014),
            4334: (-31.59, 31.301),
            4550: (-16.279, 15.504),
        }[n]
        body = p.intersection(sh.box(lo, -20, hi, 20))
        for wing in sh.get_parts(p.difference(body)):
            if wing.area > 0.314:
                prism(m, wing, 1.488, 5.892, BRICK, "brick", roof=IRON)
    prism(m, body, 1.359, top, color, "paint", axis, ridge, rise, tone)
    if n in (3866, 3895):
        # Each of these short ridges has a broken ventilating cap.
        m.box(0.433, ridge, top - 0.109, 11.061, 0.988, 0.312, IRON)
    if n == 4143:
        return
    if n == 3863:
        frame(m, q[3], q[4])
        for x in (-9.293, 1.938, 9.019):
            opening(m, x, 0.127, z + 1.024, 3.213, 1.239, 3, 1, IRON, GLASS)
        m.angles.pop()
        return
    w = frame(m, q[spec["front"]], q[spec["front"] + 1])
    eave = top - rise * max(
        abs(body.bounds[axis] - ridge), abs(body.bounds[axis + 2] - ridge)
    )
    count = {3460: 2, 3647: 2, 4334: 5, 4550: 3, 4182: 2, 3710: 2}.get(n, 1)
    for i in range(count):
        x = w * ((i + 0.423) / count - 0.5)
        shutter(m, x, z, min(5.768, 0.414 * w / count), min(eave - z - 0.953, 5.756))
        m.box(x + w / count * 0.307, -0.132, z - 0.46, 1.093, 0.238, 2.779, IRON)
        if n in (3710, 3847, 3977):
            opening(
                m,
                x + w / count * 0.276,
                0.212,
                z + 2.68,
                min(4.681, w * 0.227 / count),
                1.084,
                4,
                1,
                LIGHT,
            )
    if n in (3460, 3647):
        m.box(0, -0.087, z - 0.63, w, 0.219, 0.974, BRICK, "brick")
        for i in np.arange(-w / 2 + 0.252, w / 2, 0.473):
            m.box(i, -0.066, z + 6.69, 0.053, 0.161, eave - z - 6.784, LIGHT)
    m.angles.pop()


def stores(m):
    # Two bands of low returns and clear gaps at the former mapped store.
    for x, y, w, h in (
        (-4.876, -0.104, 4.632, 11.69),
        (2.19, 1.774, 2.622, 8.267),
        (8.885, -0.435, 1.605, 11.117),
    ):
        m.box(x, y, 2.868, w, h, 3.448, LIGHT, "paint")
        for j in np.arange(-h / 2 + 0.817, h / 2, 1.691):
            m.box(x, y + j, 2.902, w + 0.038, 0.054, 3.477, GREY, "paint")
        for z in (4.612, 6.259):
            m.box(x, y, z, w + 0.071, h + 0.067, 0.092, IRON)


def build(m, key):
    spec = REG[key]
    n = spec["record"]
    x, y, t = spec["axes"]
    u = (math.cos(t), math.sin(t))
    q = (np.array(plans()[key]) - [x, y]) @ np.array([u, (-u[1], u[0])]).T
    site = Site(x, y, 0, t)
    if n in (3719, 3940):
        silver(site, q, n)
    elif n == 4056:
        riverside(site, sh.Polygon(q))
    elif n == 3529:
        stores(site)
    else:
        small(site, q, n, spec["floor"], spec)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
