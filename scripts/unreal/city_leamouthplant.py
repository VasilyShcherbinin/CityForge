"""North plant at Leamouth Wharf. Local origin at the NW corner."""

import json
from pathlib import Path
import math

import numpy as np

from precinct_north import rod

STUDY = json.loads(Path("studies/city-pass/leamouthplant.json").read_bytes())
KEYS = REPLACE = set(STUDY)
ZINC = (131, 136, 136)
PALE = (181, 183, 178)
GREY = (102, 110, 118)
INK = (49, 51, 56)
BLUE = (70, 97, 123)
BUFF = (149, 122, 91)


def drum(m, x, y, z, r, top, c):
    ring = [
        (x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, math.tau, 25)
    ]
    for a, b in zip(ring, ring[1:]):
        m.poly([(*a, z), (*b, z), (*b, top), (*a, top)], c, "paint")
        m.poly([(*a, top), (*b, top), (x, y, top + 0.048)], c, "paint")
        m.poly([(*b, z), (*a, z), (x, y, z)], GREY, "paint")


def walk(m, x, y, z, d):
    m.box(x, y, z, 1.141, d, 0.133, GREY, "paint")
    for s in (-1, 1):
        for h in (0.537, 1.054):
            m.box(x + s * 0.518, y, z + h, 0.041, d, 0.034, BUFF, "paint")
        for a in np.linspace(y - d / 2, y + d / 2, int(d / 1.52) + 2):
            m.box(x + s * 0.518, a, z + 0.103, 0.049, 0.048, 0.998, GREY, "paint")


def plant(m):
    for x in (0.309, 4.269, 8.117):
        for y in (0.447, 4.17, 9.416):
            m.box(x, y, 2.753, 0.278, 0.313, 5.539, GREY, "paint")
            m.box(x, y, 2.659, 0.652, 0.676, 0.814, PALE, "paint")
            for s in (-1, 1):
                rod(m, (x, y, 6.595), (x, y + s * 1.335, 8.069), 0.081, GREY, 6)
    m.box(4.323, 4.99, 8.014, 8.654, 9.981, 3.988, ZINC, "paint")
    for x in (0.027, 8.626):
        for y in np.arange(0.118, 9.921, 0.373):
            m.box(
                x, y, 8.274, 0.138, 0.048, 5.839 - 0.364 * abs(y - 4.215), PALE, "paint"
            )
        m.poly(
            [
                (x, 0, 12),
                (x, 9.98, 12),
                (x, 9.98, 12.093),
                (x, 4.215, 14.19),
                (x, 0, 12.656),
            ][:: 1 if x > 1 else -1],
            ZINC,
            "paint",
        )
    for y, z in [(0, 12.656), (9.98, 12.093)]:
        m.box(4.323, y, 11.986, 8.654, 0.151, z - 11.986, ZINC, "paint")
        m.poly(
            [
                (-0.09, y, z),
                (8.754, y, z),
                (8.754, 4.215, 14.19),
                (-0.09, 4.215, 14.19),
            ][:: 1 if y == 0 else -1],
            PALE,
            "paint",
        )
    for x, y, z, r, base in [
        (5.59, 7.247, 20.07, 2.73, 12.04),
        (4.568, 14.252, 15.37, 2.808, 7.283),
        (4.987, 20.09, 15.961, 2.752, 7.436),
    ]:
        if base < 10:
            for s in (-1, 1):
                for t in (-1, 1):
                    a = x + s * 1.874
                    b = y + t * 1.864
                    m.box(a, b, 2.74, 0.226, 0.237, base - 2.658, GREY, "paint")
                    rod(m, (a, b, 3.272), (a, y - t * 1.864, base), 0.068, GREY, 6)
            drum(m, x, y, 5.659, 1.384, base + 0.09, GREY)
        drum(m, x, y, base, r, z, PALE)
        for h in (base + 0.109, z - 1.118, z - 0.151):
            drum(m, x, y, h, r + 0.041, h + 0.076, GREY)
        for s in (-1, 1):
            m.box(
                x + r + 0.097,
                y + s * 0.263,
                base,
                0.047,
                0.04,
                z - base + 0.876,
                INK,
                "paint",
            )
        for h in np.arange(base, z + 0.636, 0.297):
            m.box(x + r + 0.118, y, h, 0.04, 0.552, 0.039, INK, "paint")
    walk(m, 7.928, 15.644, 11.106, 11.781)
    walk(m, 1.559, 14.81, 10.96, 9.829)
    m.box(4.777, 15.479, 13.687, 1.32, 12.535, 0.547, GREY, "paint")


def build(m, key):
    r = STUDY[key]
    q = np.array(r["outline"])
    o = q[r["edge"]]
    u = q[r["edge"] + 1] - o
    m.angles.append((math.atan2(u[1], u[0]), *o))
    plant(m)
    m.angles.pop()
