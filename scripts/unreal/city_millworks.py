"""Surveyed service and garage ranges along the Millbrook Road East blocks."""

import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from city_westplots import roof, GREY, INK, PALE, ZINC
from city_westyards import shutter
from port_canal import trim
from precinct_north import frame, rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/millworks.json").read_bytes())
KEYS = REPLACE = set(STUDY)
OCHRE = (179, 144, 98)
BUFF = (176, 146, 112)
SLATE = (89, 87, 82)
RUSSET = (125, 76, 53)
SAND = (194, 168, 122)


def pitch(m, p, bottom, crest, top, slope, c, axis=1, role="brick"):
    for a, b in [(-60, crest), (crest, 60)]:
        band = sh.box(-60, a, 60, b) if axis else sh.box(a, -60, b, 60)
        roof(
            m,
            p.intersection(band),
            bottom,
            lambda x, y: top - slope * abs((x, y)[axis] - crest),
            c,
            SLATE,
            role,
        )


def gable(m, x, w, z, h):
    trim(m, x, 0.087, z - 0.117, w, 0.129, PALE, 0.178)
    for s in [-1, 1]:
        edge = x + s * w / 2
        rod(m, (x, -0.148, h), (edge, -0.148, z - 0.074), 0.086, PALE)
        rod(m, (edge, -0.132, z - 0.099), (edge, -0.132, z - 4.862), 0.069, ZINC)
    m.poly(
        [(x - w / 2, -0.061, z), (x + w / 2, -0.061, z), (x, -0.061, h)],
        (77, 75, 71),
        "paint",
    )


def citywest(m, p, q):
    # Transverse ridge and blank gable visible from the neighbouring forecourt.
    pitch(
        m,
        p.intersection(sh.box(-2, -1, 10.927, 21)),
        10.64,
        5.68,
        18.896,
        0.466,
        SAND,
        0,
        "paint",
    )
    gable(m, 5.584, 10.911, 16.361, 18.916)
    for a, b, h in [
        (10.927, 20.845, 19.193),
        (20.845, 33.538, 19.587),
        (33.538, 48, 20.072),
    ]:
        pitch(
            m,
            p.intersection(sh.box(a, -1, b, 13)),
            10.747,
            5.61,
            h,
            0.393,
            SAND,
            1,
            "paint",
        )
        trim(m, (a + b) / 2, 0.178, h - 2.37, b - a, 0.194, PALE, 0.216)
        rod(m, (a, -0.148, h - 2.273), (a, -0.148, 11.608), 0.061, ZINC)
    # Shallow return lights facing the internal court.
    w = frame(m, q[2], q[3])
    for x in np.linspace(-w / 2 + 1.934, w / 2 - 1.934, 9):
        for z in [12.749, 15.149]:
            win(m, x, z, 2.274, 1.219, 3, 1, PALE, 0.16)
    m.angles.pop()
    frame(m, q[5], q[0])
    for x in [-7.515, -4.554, -1.589, 1.548, 4.459, 7.488]:
        win(m, x, 14.656, 1.753, 1.374, 2, 1, PALE)
        if abs(x) < 2:
            shutter(m, x, 0.121, 11.621, 2.419, 2.531, GREY)
        else:
            win(m, x, 12.432, 1.75, 1.446, 2, 1, PALE)
    m.angles.pop()


def garages(m, p, q, n, edge):
    ground, top, bays = {
        4338: (10.242, 12.921, 3),
        4414: (10.478, 13.061, 4),
        4962: (13.002, 15.536, 3),
        4972: (13.148, 15.666, 3),
    }[n]
    w = q[edge + 1, 0]
    c = RUSSET if n in (4338, 4962) else BUFF
    roof(m, p, ground - 0.712, top, c, GREY, "brick")
    trim(m, w / 2, 0.175, top - 0.134, w, 0.134, SLATE, 0.331)
    for i in range(bays):
        x = (i + 0.5) * w / bays
        colour = (PALE, GREY, ZINC, PALE)[(i + n) % 4]
        trim(m, x, 0.071, ground - 0.417, 2.798, 2.591, INK, 0.116)
        trim(m, x, 0.103, ground - 0.289, 2.655, 2.355, colour, 0.158)
        for j in range(4):
            trim(m, x, 0.126, ground + 0.342 + 0.487 * j, 2.662, 0.027, SLATE)
        trim(m, x, 0.152, ground + 0.901, 0.191, 0.072, INK)
    for x in [0.162, w - 0.163]:
        rod(m, (x, -0.132, ground - 0.512), (x, -0.132, top - 0.113), 0.056, ZINC)


def house(m, p):
    pitch(m, p, 5.173, 4.045, 14.321, 0.537, RUSSET, 0)
    for x in (1.871, 5.981):
        for z in (7.324, 10.271):
            win(m, x, z, 1.447, 1.382, 2, 2, PALE)
    trim(m, 3.965, 0.155, 5.941, 1.156, 2.411, ZINC, 0.318)
    trim(m, 3.965, 0.616, 8.256, 1.717, 0.179, PALE, 0.694)
    m.angles.append((math.pi / 2, 8.509, 0))
    for x in [2.422, 6.765]:
        for z in (7.149, 10.26):
            win(m, x, z, 1.13, 1.42, 2, 2, PALE)
    m.angles.pop()


def other(m, p, n):
    # The two low roofs behind Mountbatten have different slopes.
    if n == 4234:
        pitch(m, p, 10.193, 5.382, 14.775, 0.106, PALE, 0, "paint")
        shutter(m, 4.04, 0.213, 11.129, 4.302, 2.712, GREY)
        win(m, 8.352, 12.31, 2.156, 1.034, 3, 1, INK)
        return
    if n == 4316:
        roof(
            m,
            p.intersection(sh.box(-1, -2, 19, 4.209)),
            10.425,
            14.231,
            BUFF,
            GREY,
            "brick",
        )
        roof(
            m,
            p.intersection(sh.box(-1, 4.209, 19, 13)),
            10.425,
            lambda x, y: 16.292 - 0.083 * y,
            PALE,
            SLATE,
        )
        trim(m, 8.5, 0.176, 14.042, 17.346, 0.151, ZINC, 0.307)
        for x in (2.081, 6.311, 10.673, 15.084):
            shutter(m, x, 0.148, 11.423, 3.414, 2.286, GREY)
        return
    if n == 4778:
        for a, b, h in [(-1, 10.877, 17.896), (10.877, 22, 18.699)]:
            pitch(
                m, p.intersection(sh.box(a, -1, b, 9)), 10.634, 3.876, h, 0.453, OCHRE
            )
        for x in np.linspace(1.756, 18.476, 6):
            for z in (12.282, 14.735):
                win(m, x, z, 1.921, 1.22, 3, 1, PALE)
    if n == 4946:
        pitch(m, p, 11.336, 3.921, 19.098, 0.413, BUFF)
        for x in (2.861, 7.952):
            shutter(m, x, 0.133, 12.49, 3.136, 3.16, GREY)
            win(m, x, 15.951, 2.839, 0.886, 3, 1, INK)
    if n == 4880:
        pitch(m, p, 11.392, 3.438, 17.182, 0.407, PALE, 1, "paint")
        for x in (3.052, 14.107, 18.909):
            shutter(m, x, 0.165, 12.357, 3.524, 2.772, GREY)
        win(m, 8.615, 13.711, 4.598, 1.072, 5, 1, INK)


def build(m, key):
    site = STUDY[key]
    xy = np.array(site["outline"])
    i = site["edge"]
    o = xy[i]
    u = xy[i + 1] - o
    u /= np.linalg.norm(u)
    q = (xy - o) @ np.array([u, [-u[1], u[0]]]).T
    p = sh.Polygon(q)
    m.angles.append((math.atan2(u[1], u[0]), *o))
    n = site["record"]
    if n == 4819:
        citywest(m, p, q)
    elif n in (4338, 4414, 4962, 4972):
        garages(m, p, q, n, i)
    elif n == 4044:
        house(m, p)
    else:
        other(m, p, n)
    m.angles.pop()
