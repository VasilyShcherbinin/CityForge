"""Casita Park spans two legacy plots. Absolute levels in metres ODN.

The May 2024 EA cloud and Studio Four floor plan supersede a cleared site
in the legacy roof grid. Maintain the plot split at the old party wall.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import DARK, WHITE
from port_canal import trim
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/bawar.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


BUFF = (191, 161, 114)
BASE = (66, 58, 54)
BAND = (92, 80, 72)
ATTIC = (39, 41, 49)
ALLOY = (150, 154, 155)
GLASS = (60, 74, 81)
SIGN = (-3.874, -1.085)
CORNICE = 16.555
ROOF = 19.542


def axes(s):
    a, b = np.asarray(s["a"]), np.asarray(s["b"])
    u = (b - a) / np.linalg.norm(b - a)
    return a, np.column_stack((u, [-u[1], u[0]]))


def blockers():
    a, ax = axes(next(iter(STUDY.values()))["design"])
    return [(*(a + ax @ SIGN), 0.121)]


def mass(m, p, north):
    # The lower block survives behind the studios, with its own ascending
    # tiled roof rising into the parapet of the St Mary Street parade.
    if north:
        zone(m, p, (-1, 14.205, 11, 20.947), 3.682, 8.146, 8.146, BAND)
        zone(m, p, (-1, 20.947, 11, 30.385), 3.682, 10.147, 13.702, BUFF, "brick", 1)
    extent = (-1, -1, 16, 14.205)
    zone(m, p, extent, 3.763, 7.842, 7.842, BASE)
    zone(m, p, extent, 7.826, CORNICE, CORNICE, BUFF)
    top = sh.union(sh.box(-1, -1, 6.043, 8.961), sh.box(6.043, -1, 16, 11.979))
    zone(
        m,
        p.intersection(top),
        (-1, 0.306, 16, 13),
        CORNICE - 0.007,
        ROOF,
        ROOF,
        ATTIC,
        "paint",
    )


def opening(m, x, z, d):
    # The upper casement in the right hand light opens independently.
    win(m, x, z, 1.184, 2.102, 2, 1, WHITE, d, GLASS)
    trim(m, x + 0.297, d + 0.026, z + 1.242, 0.594, 0.051, WHITE, 0.053)
    trim(m, x - 0.069, d + 0.034, z + 0.959, 0.031, 0.19, ALLOY, 0.061)


def front(m, north):
    lo, hi = (0.0, 9.6759) if north else (9.6759, 14.895)
    mid = (lo + hi) * 0.5
    w = hi - lo
    # South wall departs from the common face by 12 cm at the end.
    d = 0.174 if north else 0.286
    for z in (10.531, 13.363, 16.184):
        trim(m, mid, d - 0.084, z, w, 0.216, BAND, 0.231, "brick")
    trim(m, mid, 0.214, 19.194, w, 0.381, (63, 67, 75), 0.752)
    trim(m, mid, 0.236, 19.519, w, 0.084, ALLOY, 0.762)
    for i in range(3) if north else (3, 4):
        x = 1.595 + i * 2.919
        for j, z in enumerate((8.096, 10.928, 13.76, 16.741)):
            level = d if j < 3 else -0.179
            opening(m, x, z, level)
            for u in (-0.783, 0.818):
                rod(
                    m,
                    (x + u, -level + 0.091, z + 2.255),
                    (x + u, -level - 0.052, z + 2.255),
                    0.068,
                    WHITE,
                    8,
                )
    if north:
        win(m, 3.037, 4.932, 4.813, 2.689, 5, 1, WHITE, d, GLASS)
        trim(m, 3.037, d + 0.017, 6.961, 4.831, 0.067, WHITE, 0.088)
        trim(m, 4.707, d + 0.139, 5.643, 0.041, 0.942, ALLOY, 0.148)
        trim(m, 5.932, 0.122, 5.922, 0.554, 0.522, ATTIC, 0.134)
        trim(m, 5.932, 0.148, 6.162, 0.195, 0.195, (208, 91, 37), 0.072)
        for j in range(3):
            trim(
                m,
                5.932,
                0.157,
                6.064 - 0.047 * j,
                0.325 - 0.059 * j,
                0.025,
                WHITE,
                0.061,
            )
        win(m, 7.433, 5.021, 1.173, 2.062, 2, 1, WHITE, d, GLASS)
        trim(m, 7.714, d + 0.017, 6.251, 0.589, 0.056, WHITE, 0.059)
        lamps = (5.927,)
    else:
        win(m, 10.983, 5.023, 1.041, 2.064, 1, 1, WHITE, d, GLASS)
        trim(m, 10.983, d + 0.012, 6.296, 1.05, 0.051, WHITE, 0.053)
        trim(m, 13.567, d, 4.869, 1.737, 2.273, WHITE, 0.263)
        for i in range(16):
            trim(m, 13.567, d + 0.026, 5.014 + 0.126 * i, 1.536, 0.043, ALLOY, 0.051)
        trim(m, 13.567, d + 0.059, 4.899, 0.052, 2.163, WHITE, 0.084)
        lamps = (9.984, 12.222)
    for x in lamps:
        rod(m, (x, 0, 7.053), (x, -d - 0.027, 7.053), 0.163, ALLOY, 12)
        rod(m, (x, -d - 0.012, 7.053), (x, -d - 0.073, 7.053), 0.135, WHITE, 12)


def flank(m):
    frame(m, (0, 14.205), (0, 0))
    for z in (10.531, 13.363, 16.184):
        trim(m, 0.005, 0.092, z, 14.219, 0.216, BAND, 0.218, "brick")
    for z in (9.146, 11.978, 14.81):
        win(m, -3.083, z, 1.207, 0.862, 2, 1, WHITE, 0.136, GLASS)
    trim(m, 2.782, 0.212, 19.194, 9.081, 0.381, (62, 65, 76), 0.487)
    trim(m, 2.782, 0.239, 19.519, 9.081, 0.084, ALLOY, 0.519)
    rod(m, (-7.003, -0.211, 15.861), (-1.852, -0.211, 16.19), 0.096, DARK)
    rod(m, (-7.003, -0.211, 15.861), (-7.003, -0.211, 4.571), 0.075, DARK)
    m.angles.pop()


def forecourt(m):
    x, y = SIGN
    rod(m, (x, y, 4.307), (x, y, 7.691), 0.053, ALLOY, 9)
    rod(m, (x, y + 0.028, 7.275), (x, y - 0.048, 7.275), 0.292, ALLOY, 12)
    trim(m, x, -y + 0.071, 7.512, 0.741, 0.134, ALLOY, 0.139)
    # Ground level varies along the paved return. Keep the bay stripes
    # on short low kerbs below the lowest doors.
    for x, z in ((-0.451, 4.853), (-2.849, 4.813), (-5.247, 4.785)):
        m.box(x, 2.816, z - 0.121, 0.084, 4.564, 0.138, (200, 197, 182), "plain")


def build(m, key):
    s = STUDY[key]["design"]
    a, ax = axes(s)
    # Common origin at north-west corner keeps five bays continuous.
    frame(m, a - ax[:, 0], a + ax[:, 0])
    p = sh.Polygon((outlines()[key] - a) @ ax)
    north = s["style"] == "north"
    mass(m, p, north)
    front(m, north)
    if north:
        flank(m)
        forecourt(m)
    m.angles.pop()
