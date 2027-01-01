"""Northam wash plant and service ranges. Retain rail clearance through both portals."""

import json
from pathlib import Path
import math

import numpy as np
import shapely as sh
from city_millworks import pitch
from city_westplots import roof
from port_canal import trim
from precinct_north import frame, rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/washline.json").read_bytes())
KEYS = REPLACE = set(STUDY)
ZINC = (131, 136, 136)
PALE = (181, 183, 178)
GREY = (102, 110, 118)
INK = (49, 51, 56)
BLUE = (70, 97, 123)
BUFF = (149, 122, 91)


def shutter(m, x, z, w, h, c):
    trim(m, x, 0.088, z, w + 0.135, h + 0.107, INK, 0.14)
    trim(m, x, 0.113, z, w, h, c, 0.091)
    for y in np.arange(0.16, h, 0.219):
        trim(m, x, 0.122, z + y, w, 0.022, GREY, 0.074)
    trim(m, x, 0.145, z + 0.873, 0.23, 0.057, INK, 0.114)


def wash(m, p):
    for yl, yh in ((-0.11, 3.15), (3.15, 9.5)):
        plate = p.intersection(sh.box(-1, yl, 68, yh))
        top = lambda y: 11.122 - 0.104 * abs(y - 3.15)
        for part in sh.get_parts(plate):
            for f in sh.get_parts(sh.constrained_delaunay_triangles(part)):
                m.poly(
                    [
                        (x, y, top(y))
                        for x, y in list(sh.orient_polygons(f).exterior.coords)[:-1]
                    ],
                    PALE,
                    "paint",
                )
    for a, b in zip(list(p.exterior.coords), list(p.exterior.coords)[1:]):
        side = min(a[0], b[0]) > 66.4 or max(a[0], b[0]) < 0.1
        w = frame(m, a, b)
        if side:
            trim(m, 0, 0.08, 9.631, w, 1.18, BLUE, 0.178)
            trim(m, 0, 0.09, 9.533, w, 0.107, PALE, 0.167)
        else:
            z = 10.98 - 0.104 * abs(0.5 * (a[1] + b[1]) - 3.15)
            trim(m, 0, 0.042, 3.115, w, z - 3.095, PALE, 0.148)
            trim(m, 0, 0.057, 3.215, w, 1.118, GREY, 0.139)
            for x in np.arange(-w * 0.5 + 0.205, w * 0.5, 0.411):
                trim(m, x, 0.079, 4.348, 0.036, z - 4.339, ZINC, 0.131)
            for x in np.linspace(
                -w * 0.5 + 0.086, w * 0.5 - 0.086, max(2, int(w / 5) + 1)
            ):
                trim(m, x, 0.131, 3.108, 0.156, z - 3.06, BLUE, 0.182)
        m.angles.pop()
    for x in np.linspace(0.207, 66.284, 13):
        for s in [-1, 1]:
            rod(m, (x, 3.15, 11.12), (x, 3.15 + s * 3.144, 10.78), 0.061, PALE, 6)
            m.box(x, 3.15 + s * 2.923, 3.028, 0.237, 0.25, 7.732, GREY, "paint")
            trim(m, x, 0.123 if s < 0 else -6.014, 10.399, 0.21, 0.423, BLUE)
            m.box(
                x, 3.15 + s * 2.923, 3.464, 0.255, 0.274, 1.104, (224, 171, 49), "paint"
            )
    for side in [-1, 1]:
        m.box(33.186, 3.186 + side * 0.717, 3.52, 66.02, 0.078, 0.13, INK, "paint")


def garages(m, p):
    roof(m, p, 2.507, 5.146, BUFF, ZINC, "brick")
    trim(m, 16.823, 0.171, 5.012, 33.755, 0.123, GREY, 0.312)
    for i in range(11):
        shutter(m, 1.534 + 3.057 * i, 2.824, 2.604, 2.029, PALE if i % 4 else ZINC)
    for x in (0.117, 15.297, 33.494):
        rod(m, (x, -0.164, 2.816), (x, -0.164, 5.044), 0.055, INK, 7)


def workshop(m, p):
    side = p.intersection(sh.box(11.877, 7.9, 18, 18.32))
    roof(m, side, 2.69, 8.653, BUFF, GREY, "brick")
    pitch(m, p.difference(side), 2.67, 6.29, 8.861, 0.207, ZINC, 0, "paint")
    w = frame(m, (16.34, 25.4), (0, 25.42))
    for x in [-4.2, 0.9, 5.325]:
        shutter(m, x, 3.062, 3.41, 3.109, GREY)
        win(m, x, 6.782, 3.252, 0.822, 5, 1, INK, 0.119)
    m.angles.pop()
    w = frame(m, (16.35, 8.86), (16.34, 25.41))
    for x in (-5.44, -2.33):
        win(m, x, 5.671, 2.39, 1.581, 3, 2, PALE)
    trim(m, -0.151, 0.169, 3.076, 1.171, 2.367, BLUE, 0.209)
    m.angles.pop()


def build(m, key):
    r = STUDY[key]
    q = np.array(r["outline"])
    o = q[r["edge"]]
    u = q[r["edge"] + 1] - o
    u /= np.linalg.norm(u)
    p = sh.Polygon((q - o) @ np.array([u, [-u[1], u[0]]]).T)
    m.angles.append((math.atan2(u[1], u[0]), *o))
    {4573: wash, 4944: garages, 3966: workshop}[r["record"]](m, p)
    m.angles.pop()
