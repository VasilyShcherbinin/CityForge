"""White security annex on the south-eastern corner of Furniture Village.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See serviceyard.json for reference views and limitations.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import door, lamp, rain
from city_swift import locality
from city_westplots import frame, rod, roof, sign, trim, win

STUDY = json.loads(Path("studies/city-pass/serviceyard.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in data["buildings"] + data["extension"]
        if r["id"] in KEYS
    }


BRICK = (153, 78, 52)
BUFF = (186, 117, 86)
SOOT = (108, 58, 49)
INK = (45, 48, 53)
BLACK = (28, 34, 40)
GREY = (91, 88, 83)
IRON = (109, 119, 124)
LIGHT = (209, 208, 198)
PALE = (177, 183, 184)
BLUE = (31, 66, 117)
RED = (159, 47, 40)
OCHRE = (210, 159, 63)
DARK = (47, 64, 78)
PINE = (89, 104, 65)
FELT = (108, 99, 94)
TILE = (91, 81, 77)


MOSS = (112, 107, 74)
METAL = (192, 186, 166)
GREEN = (55, 93, 74)
SAGE = (134, 148, 111)
ICE = (213, 216, 212)
NEAR = (83, 90, 96)
DUST = (102, 95, 88)
POSTS = (
    (-6.764, -1.637),
    (-5.045, -1.647),
    (-3.321, -1.608),
    (-1.577, -1.649),
    (1.945, -1.655),
    (3.693, -1.692),
    (5.415, -1.681),
    (7.127, -1.637),
)
HOUSING = (207, 207, 197)
BLUEPOST = (45, 79, 125)
CONCRETE = (144, 140, 129)


def blockers():
    _, mid, ax = locality(next(iter(STUDY.values()))["design"])
    return [(*(mid + ax @ np.array(point)), 0.167) for point in POSTS]


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    body = sh.Polygon((np.array(STUDY[key]["solid_ring"]) - mid) @ ax)
    frame(m, s["a"], s["b"])
    # Do not extend this wall to the warehouse. The inset points in the gap
    # include pavement and two high returns along the service fence.
    apron = sh.Polygon(q).intersection(
        sh.Polygon([(-15, 2.483), (12, 13.283), (12, 18), (-15, 18)])
    )
    roof(m, apron, 2.876, 3.348, CONCRETE, CONCRETE)
    roof(m, body, 2.831, 6.533, HOUSING, LIGHT)
    v = np.array(body.exterior.coords)
    for a, b in pairwise(v):
        w = frame(m, b, a)
        trim(m, 0, 0.109, 2.84, w + 0.157, 0.714, INK, 0.174)
        trim(m, 0, 0.154, 6.447, w + 0.311, 0.131, GREY, 0.279)
        trim(m, 0, 0.127, 6.376, w + 0.278, 0.091, PALE, 0.211)
        for x in np.linspace(-w / 2 + 0.048, w / 2 - 0.052, round(w / 1.376) + 1):
            trim(m, x, 0.053, 3.529, 0.022, 2.794, PALE, 0.095)
        for h in [4.438, 5.352, 6.238]:
            trim(m, 0, 0.054, h, w, 0.023, PALE, 0.089)
        m.angles.pop()
    for x, width in [(-3.689, 3.524), (3.714, 3.595)]:
        win(m, x, 4.383, width, 0.987, 3, 1, METAL, 0.139, DARK)
        trim(m, x, 0.207, 4.236, width + 0.265, 0.101, IRON, 0.367)
    trim(m, 0.121, 0.133, 3.217, 1.834, 2.245, INK, 0.175)
    win(m, 0.126, 3.473, 1.474, 1.829, 2, 1, IRON, 0.184, DARK)
    trim(m, 0.367, 0.262, 3.931, 0.054, 0.653, PALE, 0.161)
    trim(m, 0.119, 0.229, 5.636, 2.424, 0.331, BLUE, 0.275)
    sign(m, "SECURITY", 0.119, 0.245, 5.802, 2.102, 0.176, ICE)
    for side in (-1, 1):
        lamp(m, side * 5.926, 5.921)
    frame(m, (6.587, 0), (1.855, 9.225))
    win(m, -2.881, 4.38, 3.254, 0.981, 3, 1, LIGHT, 0.176, DARK)
    win(m, 1.929, 4.376, 3.482, 0.976, 3, 1, LIGHT, 0.183, DARK)
    rain(m, 4.973, 3.213, 6.512, IRON)
    m.angles.pop()
    frame(m, (1.855, 9.225), (-9.029, 4.872))
    door(m, 2.842, 3.35, IRON)
    for j in range(7):
        trim(m, -1.482, 0.145, 4.923 + j * 0.075, 1.011, 0.045, DUST, 0.172)
    m.angles.pop()
    for x, y in POSTS:
        for z, h, c in [
            (2.944, 1.182, BLUEPOST),
            (4.098, 0.066, RED),
            (4.164, 0.063, BLUEPOST),
        ]:
            rod(m, (x, y, z), (x, y, z + h), 0.093, c, 8)
    m.angles.pop()
