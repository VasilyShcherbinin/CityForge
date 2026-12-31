"""West Quay Retail Park, Southampton. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import (
    DARK,
    GREY,
    INK,
    WHITE,
    locality,
)
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/retailwest.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


IVORY = (202, 193, 175)
CLAY = (123, 73, 55)
LIMESTONE = (167, 151, 128)
GLASS = (43, 54, 65)
ZINC = (115, 116, 121)
AMBER = (191, 139, 74)


def blockers():
    return [
        [*(cen + ax @ np.array([x, -2.738])), 0.106]
        for item in STUDY.values()
        for s in [item["design"]]
        for _, cen, ax in [locality(s)]
        for x, z in s.get("paving", [])
    ] + [
        [*(cen + ax @ np.array([x, -2.208])), 0.109]
        for item in STUDY.values()
        for _, cen, ax in [locality(item["design"])]
        for x in (-3.634, 3.634)
    ]


ALLOY = (183, 184, 181)
SEA = (43, 74, 79)


RED = (148, 39, 44)
PAPER = (219, 219, 212)
SIGNS = {
    "C3326": ("MOUNTAIN WAREHOUSE", (43, 73, 65), PAPER),
    "C3340": ("Argos", RED, PAPER),
    "C3361": ("MATALAN", PAPER, RED),
    "C3371": ("mamas & papas", DARK, PAPER),
    "C3385": ("JD", INK, PAPER),
    "C3360": ("", (168, 165, 156), DARK),
    "C3369": ("British Heart Foundation", RED, PAPER),
    "C3383": ("Boots", (44, 58, 93), PAPER),
    "C3400": ("bensons for beds", (66, 44, 82), PAPER),
    "C3413": ("the food WAREHOUSE", RED, PAPER),
    "C3429": ("currys", (71, 52, 109), PAPER),
    "C3440": ("SMYTHS", (47, 108, 141), (225, 190, 76)),
}


def shell(m, p, s):
    g, h = s["ground"], s["ridge"]
    x, y, r, t = p.bounds
    start = len(m.parts["tile"])
    if s["style"] == "west":
        zone(
            m,
            p,
            (x - 0.117, y - 0.132, r + 0.133, t + 0.129),
            g - 1.462,
            g + 6.681,
            h,
            PAPER,
            "paint",
            1,
        )
    elif s["style"] == "pair":
        # Shared high span falls to two lower eaves on the outer edges.
        a, b = (-11.16, 29.62) if s["number"] == "C3413" else (-35.76, 9.71)
        zone(
            m,
            p,
            (a, y - 0.155, b, t + 0.177),
            g - 1.399,
            g + 7.307,
            h,
            PAPER,
            "paint",
            0,
        )
    else:
        zone(
            m,
            p,
            (x - 0.147, y - 0.165, r + 0.185, t + 0.166),
            g - 1.232,
            g + 7.115,
            h,
            PAPER,
            "paint",
            0,
        )
    roofs = m.parts["tile"]
    flat = roofs[start:]
    del roofs[start:]
    m.parts["paint"].extend((tri, ALLOY) for tri, _ in flat)


def store(m, w, s):
    n, z = s["number"], s["sill"]
    name, c, letters = SIGNS[n]
    closed = n == "C3360"
    # Continuous horizontal cladding and pale steel uprights.
    for x in np.linspace(-w * 0.479, w * 0.479, round(w / 4.194) + 1):
        trim(m, x, 0.149, z - 0.576, 0.106, 7.169, ALLOY, 0.231)
    for j in range(5):
        trim(m, 0, 0.074, z + 4.411 + j * 0.46, w - 0.108, 0.024, ALLOY, 0.137)
    trim(m, 0, 0.103, z - 0.557, w - 0.061, 0.995, ZINC, 0.211)
    for sg in (-1, 1):
        width = w * 0.5 - 3.778
        x = sg * (3.027 + width / 2)
        win(m, x, z + 0.497, width, 2.673, round(width / 1.671), 1, ALLOY, 0.228, SEA)
        trim(m, x, 0.289, z + 2.821, width, 0.066, ALLOY, 0.083)
        if closed:
            trim(m, x, 0.311, z + 0.339, width, 2.872, RED, 0.182)
            for i in range(round(width / 2)):
                trim(
                    m,
                    x - width / 2 + 1.043 + i * 2,
                    0.354,
                    z + 2.363,
                    1.841,
                    0.134,
                    WHITE,
                    0.098,
                )
        elif n == "C3383":
            trim(m, x, 0.255, z + 0.41, width, 1.853, c, 0.124)
            for j in (-1, 0, 1):
                trim(m, x + j * 1.124, 0.311, z + 1.656, 0.674, 0.224, WHITE, 0.114)
        elif n == "C3429" and sg < 0:
            trim(m, x, 0.253, z + 0.411, width, 2.398, c, 0.126)
            for j in (-1, 0, 1):
                trim(m, x + j * 1.687, 0.279, z + 0.406, 0.079, 2.412, ALLOY, 0.133)
        elif n == "C3369":
            trim(m, x, 0.317, z + 2.684, width, 0.599, c, 0.138)
            sign(m, "Home", x, 0.344, z + 2.995, 2.389, 0.381, WHITE)
            trim(m, x, 0.323, z + 0.382, width, 0.218, DARK, 0.194)
        elif n == "C3326":
            trim(m, x, 0.211, z + 3.723, 2.176, 2.547, ZINC, 0.246)
            trim(m, x, 0.243, z + 3.867, 1.977, 2.201, c, 0.147)
            for j in range(4):
                trim(
                    m,
                    x,
                    0.302,
                    z + 4.451 + 0.213 * j,
                    1.473 - 0.123 * j,
                    0.076,
                    WHITE,
                    0.066,
                )
        elif n in ("C3413", "C3340", "C3440"):
            for j in range(2):
                trim(m, x + j * 0.796 - 0.398, 0.267, z + 1.194, 0.719, 1.011, c, 0.056)
            for j in range(3):
                trim(m, x, 0.313, z + 1.492 + 0.158 * j, 0.982, 0.039, WHITE, 0.097)
        elif n in ("C3361", "C3385"):
            trim(m, x, 0.285, z + 0.34, width, 0.24, DARK, 0.142)
            trim(m, x, 0.316, z + 2.345, width, 0.054, ALLOY, 0.233)
    win(m, 0, z + 0.038, 5.731, 3.319, 6, 1, ALLOY, 0.294, SEA)
    trim(m, 0, 0.349, z + 2.458, 5.76, 0.084, ALLOY, 0.117)
    trim(m, 0, 0.396, z + 3.201, 5.933, 0.678, c, 0.479)
    if name:
        sign(m, name, 0, 0.428, z + 3.537, 5.116, 0.464, letters)
    if not closed:
        for x in (-1.041, 1.041):
            trim(m, x, 0.361, z + 0.112, 0.041, 2.292, ALLOY, 0.095)
            trim(m, x * 0.191, 0.401, z + 0.813, 0.043, 0.881, ALLOY, 0.158)
        trim(m, 0, 0.361, z + 0.944, 5.755, 0.067, ALLOY, 0.125)
    if closed:
        trim(m, 0, 0.474, z - 0.227, 5.838, 3.521, RED, 0.238)

    # White-framed glazed walkway and paired mast. Lettering follows
    # the dated leasing plan, never painted into the input imagery.
    for side in (-1, 1):
        u = side * (w * 0.25 + 2.081)
        span = w * 0.5 - 4.247
        trim(m, u, 2.142, z + 3.431, span, 0.048, (115, 146, 156), 2.206, "glass")
        trim(m, u, 2.238, z + 3.414, span, 0.107, ALLOY, 0.126)
        for x in np.linspace(u - span / 2, u + span / 2, round(span / 2.091) + 1):
            trim(m, x, 2.236, z + 3.359, 0.087, 0.146, ALLOY, 2.318)
            rod(m, (x, -2.193, z + 3.531), (x, -0.07, z + 4.403), 0.029, GREY)
        for j in range(3):
            x0 = side * 1.421 * j
            x1 = side * 1.421 * (j + 1)
            z0 = z + 4.862 - 0.361 * j
            z1 = z0 - 0.361
            m.poly(
                [(x0, -3.114, z0), (x1, -3.114, z1), (x1, 0, z1), (x0, 0, z0)],
                (145, 163, 167),
                "glass",
            )
            for y in (0.228, 1.71, 3.146):
                rod(m, (x0, -y, z0), (x1, -y, z1), 0.084, WHITE)
            rod(m, (x0, -3.268, z0), (x0, 0.176, z0), 0.048, WHITE)
        u = 3.634 * side
        trim(m, u, 2.278, z - 0.536, 0.156, 12.541, ALLOY, 0.175)
        rod(m, (u, -2.191, z + 8.511), (side * 4.282, -3.114, z + 3.774), 0.032, GREY)

    for height in (5.857, 8.762, 11.172):
        trim(m, 0, 2.256, z + height, 7.382, 0.078, ALLOY, 0.117)
    if name:
        trim(m, 0, 2.379, z + 6.118, 7.079, 2.334, c, 0.294)
        if n == "C3340":
            trim(m, 0, 2.402, z + 6.143, 7.017, 2.247, (93, 152, 167), 0.143)
            trim(m, 0, 2.427, z + 6.116, 4.283, 2.322, RED, 0.108)
            sign(m, name, 0, 2.473, z + 7.193, 3.747, 1.166, PAPER)
        elif n in ("C3413", "C3369", "C3326"):
            a, b = {
                "C3413": ("the food", "WAREHOUSE"),
                "C3369": ("British Heart", "Foundation"),
                "C3326": ("MOUNTAIN", "WAREHOUSE"),
            }[n]
            sign(m, a, 0, 2.427, z + 7.773, 6.518, 0.812, letters)
            sign(m, b, 0, 2.431, z + 6.745, 6.573, 0.877, letters)
        else:
            sign(m, name, 0, 2.436, z + 7.213, 6.627, 1.337, letters)
    if n == "C3385":
        for side in (-1, 1):
            x = side * 6.198
            frame(m, (x, -0.107), (x, -2.107))
            trim(m, 0, 0.084, z + 2.784, 1.941, 0.526, INK, 0.176)
            sign(m, "JD", 0, 0.119, z + 3.056, 0.839, 0.381, WHITE)
            m.angles.pop()
    for x, g in s["paving"]:
        trim(m, x, 2.825, g - 0.364, 0.139, 1.212, (42, 63, 96), 0.146)
        trim(m, x, 2.834, g + 0.741, 0.154, 0.051, RED, 0.161)


def build(m, key):
    s = STUDY[key]["design"]
    w, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    shell(m, p, s)
    store(m, w, s)
    m.angles.pop()
