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


def masts(s, w):
    if s["number"] == "C3371":
        return [w / 2 - 3.342]
    if s["number"] == "C3385":
        return [-w / 2 + 3.342]
    if "portal" in s:
        p = s["portal"]
        return [p["axis"] + d * p["pitch"] for d in (-0.5, 0.5)]
    return [-3.634, 3.634]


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
        for w, cen, ax in [locality(item["design"])]
        for x in masts(item["design"], w)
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
    "C3440": ("SMYTHS", (18, 131, 173), (222, 194, 51)),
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
        elif n in ("C3413", "C3340"):
            for j in range(2):
                trim(m, x + j * 0.796 - 0.398, 0.267, z + 1.194, 0.719, 1.011, c, 0.056)
            for j in range(3):
                trim(m, x, 0.313, z + 1.492 + 0.158 * j, 0.982, 0.039, WHITE, 0.097)
        elif n == "C3385":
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


def portal(m, w, s):
    """Converted units 4, 6 and 9. All offsets measured along the car park edge."""
    n, z = s["number"], s["sill"]
    p = s["portal"]
    x = p["axis"]
    matalan = n == "C3361"
    smyths = n == "C3440"
    name, fill, ink = SIGNS[n]
    # Shallow cladding joints above the storefront and dark plinth.
    trim(m, 0, 0.126, z - 0.51, w - 0.047, 0.95, (62, 59, 55), 0.153)
    for j in range(5):
        trim(m, 0, 0.073, z + 3.641 + j * 0.781, w - 0.098, 0.028, ALLOY, 0.094)
    if matalan:
        # Full-height glass runs past the mast on the JD side.
        win(m, 1.21, z + 0.185, 22.7, 5.825, 11, 2, ALLOY, 0.227, SEA)
        win(m, 12.887, z + 0.071, 1.174, 2.422, 1, 1, ALLOY, 0.234)
        for a in (-12.811, -11.47):
            trim(m, a, 0.164, z + 1.123, 0.937, 1.423, PAPER, 0.197)
            trim(m, a, 0.212, z + 2.214, 0.911, 0.219, RED)
    else:
        for side in (-1, 1):
            span = w * 0.5 - 3.216
            mid = side * (3.039 + span * 0.5)
            win(m, mid, z + 0.443, span, 2.548, 4, 1, ALLOY, 0.233, SEA)
            if smyths:
                # Window vinyl shown during the conversion. No poster images used.
                a = mid + side * 0.936
                trim(m, a, 0.26, z + 0.442, 2.896, 2.568, (29, 97, 108), 0.074)
                trim(m, a, 0.284, z + 0.48, 1.325, 1.633, fill, 0.069)
                trim(m, a, 0.301, z + 1.811, 1.013, 0.211, ink)
            else:
                for j in (1.255, 2.08):
                    trim(m, mid, 0.268, z + j, span, 0.09, PAPER, 0.077)
    win(m, x, z + 0.06, 4.235, 2.428, 4, 1, ALLOY, 0.344)
    for side in (-1, 1):
        trim(m, x + side * 0.153, 0.428, z + 0.735, 0.043, 1.083, PAPER, 0.103)
        trim(m, x + side * 1.045, 0.388, z + 0.082, 0.069, 2.374, ALLOY, 0.092)
    trim(m, x, 0.402, z + 1.022, 4.243, 0.057, PAPER, 0.128)
    # A flat span between the posts, then shallow falls to projecting ends.
    for u in masts(s, w):
        trim(m, u, 2.295, z - 0.421, 0.167, p["height"] + 0.421, WHITE, 0.174)
    for h in (5.21, 10.12, p["height"] - 1.37):
        trim(m, x, 2.258, z + h, p["pitch"], 0.095, ALLOY, 0.105)
    top = 5.689 if matalan else 4.981
    for a, b, h, k in (
        (-5.32, -2.43, top - 0.82, top),
        (-2.43, 2.43, top, top),
        (2.43, 5.32, top, top - 0.82),
    ):
        m.poly(
            [
                (x + a, -3.99, z + h),
                (x + b, -3.99, z + k),
                (x + b, 0, z + k),
                (x + a, 0, z + h),
            ],
            (144, 167, 168),
            "glass",
        )
        for dep in (0.228, 2.216, 4.142):
            rod(m, (x + a, -dep, z + h), (x + b, -dep, z + k), 0.086, WHITE)
        for f in np.linspace(0, 1, round((b - a) / 1.2), endpoint=False):
            u = x + a + (b - a) * f
            v = z + h + (k - h) * f
            rod(m, (u, -4.394, v), (u, 0.071, v), 0.061, ALLOY)
    rod(
        m,
        (x + 5.32, -4.394, z + top - 0.82),
        (x + 5.32, 0.071, z + top - 0.82),
        0.061,
        ALLOY,
    )
    for side in (-1, 1):
        u = x + side * p["pitch"] * 0.5
        rod(m, (u, -2.201, z + 8.037), (u, -4.184, z + top), 0.042, ALLOY)
        # Low returns stop short of the entrance, leaving its upper glazing exposed.
        a = x + side * 4.834
        b = side * (w * 0.5 - 0.211)
        span = abs(b - a)
        trim(
            m,
            (a + b) * 0.5,
            2.346,
            z + 3.331,
            span,
            0.061,
            (135, 156, 165),
            2.428,
            "glass",
        )
        trim(m, (a + b) * 0.5, 2.408, z + 3.294, span, 0.134, ALLOY, 0.122)
        for q in np.linspace(a, b, round(span / 2) + 1):
            trim(m, q, 2.46, z + 3.28, 0.081, 0.141, ALLOY, 2.542)
            rod(m, (q, -2.247, z + 3.413), (q, 0.022, z + 4.137), 0.029, ALLOY)
    if smyths:
        trim(m, x, 2.539, z + 5.573, 5.2, 4, fill, 0.27)
        for i, letter in enumerate(name):
            u = x + (i - 2.5) * 0.743
            h = z + 7.742 - 0.147 * abs(i - 2.5)
            trim(m, u, 2.563, h - 0.695, 0.716, 1.409, ink, 0.096)
            sign(m, letter, u, 2.595, h, 0.602, 0.752, RED)
        sign(m, "TOYS SUPERSTORES", x, 2.59, z + 6.293, 3.345, 0.251, ink)
        trim(m, x, 0.481, z + 3.164, 5.5, 0.8, fill, 0.232)
        sign(m, "WELCOME", x, 0.516, z + 3.564, 3.916, 0.537, PAPER)
    elif matalan:
        trim(m, x, 2.514, z + 7.401, 7.135, 3.594, fill, 0.29)
        sign(m, name, x, 2.552, z + 9.185, 6.477, 1.391, ink)
        trim(m, x, 0.469, z + 2.621, 4.257, 0.793, fill, 0.199)
        sign(m, name, x, 0.503, z + 3.013, 3.927, 0.51, ink)
    else:
        trim(m, x, 2.528, z + 5.931, 7.5, 2.4, fill, 0.291)
        sign(m, "bensons", x, 2.571, z + 7.481, 5.677, 1.012, ink)
        sign(m, "for beds", x + 1.066, 2.571, z + 6.623, 3.237, 0.608, ink)
        trim(m, x, 0.487, z + 3.273, 4.4, 1.0, fill, 0.246)
        sign(m, name, x, 0.514, z + 3.773, 4.141, 0.431, ink)


def service_entry(m, s):
    """Unit 4 rear. Keep the compound fence out until the gate line is surveyed."""
    z = s["sill"]
    trim(m, 0, 0.093, z - 0.37, 21.67, 3.696, (103, 95, 91), 0.169)
    for u, b in ((-6.972, 1.003), (7.671, 1.808)):
        win(m, u, z + 0.067, b, 2.213, 1 if u < 0 else 2, 1, ALLOY, 0.214, ZINC)
        trim(m, u, 0.278, z + 1.116, b - 0.085, 0.099, PAPER)
        trim(m, u, 0.292, z + 3.042, 0.374, 0.168, ALLOY, 0.218)
    trim(m, 9.166, 0.242, z + 1.194, 0.91, 0.56, SIGNS["C3400"][1], 0.153)
    sign(m, "Goods In", 9.166, 0.281, z + 1.469, 0.836, 0.206, PAPER)


def trolley_shelter(m, z):
    # Shelter within the paved strip next to the entrance.
    x = 6.648
    for a in (x - 1.798, x + 1.798):
        for b in (0.743, 2.232):
            trim(m, a, b, z - 0.211, 0.078, 2.427, ALLOY, 0.093)
        for h in (0.373, 0.961):
            rod(m, (a, -0.676, z + h), (a, -2.226, z + h), 0.039, ALLOY)
    trim(m, x, 2.398, z + 2.149, 3.829, 0.089, SEA, 1.864, "glass")
    trim(m, x, 2.42, z + 2.113, 3.854, 0.159, ALLOY, 0.085)
    for a in np.linspace(x - 1.135, x + 1.135, 4):
        for b in (0.734, 1.039, 1.367, 1.704):
            trim(m, a, b, z + 0.27, 0.537, 0.463, GREY, 0.044)
            trim(m, a, b + 0.04, z + 0.763, 0.582, 0.048, ALLOY, 0.136)


def shared_portal(m, w, s):
    """Unit 8 splits one tall wing canopy and central entrance across two parcels."""
    left = s["number"] == "C3371"
    hand = -1 if left else 1
    z = s["sill"]
    edge = -hand * w * 0.5

    def x(offset):
        return edge + hand * offset

    tint = (99, 133, 126) if left else SEA
    board = (56, 61, 62) if left else INK
    trim(m, 0, 0.156, z - 0.384, w - 0.043, 0.756, GREY, 0.224)
    width = w - 3.494
    mid = x(3.374 + width / 2)
    if left:
        win(m, mid, z + 0.39, width, 6.217, 3, 6, ALLOY, 0.249, tint)
        for j, t in enumerate(("mamas", "&papas")):
            sign(m, t, x(8.698), 0.336, z + 5.293 - 0.389 * j, 2.121, 0.409, PAPER)
    else:
        win(m, mid, z + 0.413, width, 2.661, 8, 1, ALLOY, 0.247, SEA)
        trim(m, x(5.119), 0.263, z + 0.402, 3.188, 2.662, INK, 0.092)
        sign(m, "JD", x(5.119), 0.289, z + 1.787, 1.778, 1.125, PAPER)
        for j in range(4):
            trim(m, x(9.377 + 1.535 * j), 0.312, z + 1.157, 0.814, 1.204, PAPER, 0.132)
            trim(m, x(9.377 + 1.535 * j), 0.345, z + 1.222, 0.707, 0.513, RED, 0.114)
    win(m, x(1.594), z + 0.021, 3.028, 6.486, 3, 4, board, 0.308, tint)
    win(m, x(1.655), z + 0.046, 2.781, 2.313, 2, 1, ALLOY, 0.378, tint)
    for u in (1.491, 1.704):
        trim(m, x(u), 0.471, z + 0.611, 0.042, 1.181, PAPER, 0.136)
    trim(m, x(1.561), 0.428, z + 2.401, 2.84, 0.79, board, 0.171)
    trim(m, x(2.558), 2.436, z + 7.217, 5, 4.9, board, 0.269)
    if left:
        for j, t in enumerate(("mamas", "&papas")):
            sign(m, t, x(2.558), 2.477, z + 10.172 - 1.015 * j, 4.237, 0.969, PAPER)
            sign(m, t, x(1.56), 0.47, z + 2.994 - 0.363 * j, 1.664, 0.333, PAPER)
    else:
        sign(m, "JD", x(2.558), 2.479, z + 9.636, 3.675, 2.267, PAPER)
        sign(m, "JD", x(1.56), 0.486, z + 2.81, 1.162, 0.526, PAPER)
        for offset in (5.637, 10.784):
            a = x(offset)
            frame(m, (a, -0.107), (a, -2.107))
            trim(m, 0, 0.084, z + 2.784, 1.941, 0.526, INK, 0.176)
            sign(m, "JD", 0, 0.119, z + 3.056, 0.839, 0.381, WHITE)
            m.angles.pop()
    trim(m, x(3.342), 2.314, z - 0.431, 0.217, 12.997, WHITE, 0.23)
    for h in (7.09, 11.969):
        trim(m, x(2.519), 2.233, z + h, 5.039, 0.119, ALLOY, 0.145)
    # Two slopes meet above the party wall. Carry the outer spars
    # beyond the glass to form the distinctive projecting tips.
    for j in range(5):
        a = x(j * 1.306)
        b = x((j + 1) * 1.306)
        za = z + 6.986 - j * 0.286
        zb = za - 0.286
        m.poly(
            [(a, -4.637, za), (b, -4.637, zb), (b, 0.082, zb), (a, 0.082, za)][::hand],
            (151, 176, 175),
            "glass",
        )
        for d in (0.236, 2.22, 4.731):
            rod(m, (a, -d, za), (b, -d, zb), 0.083, WHITE)
        rod(m, (b, -5.317, zb), (b, 0.165, zb), 0.069, ALLOY)
    rod(m, (x(3.342), -2.211, z + 11.965), (x(6.53), -4.727, z + 5.571), 0.027, GREY)
    span = w - 5.714
    u = x(w - span / 2)
    trim(m, u, 2.312, z + 3.431, span, 0.074, (129, 153, 162), 2.368, "glass")
    trim(m, u, 2.372, z + 3.371, span, 0.142, WHITE, 0.13)
    for a in np.linspace(5.718, w - 0.052, 7):
        trim(m, x(a), 2.419, z + 3.316, 0.087, 0.121, ALLOY, 2.456)
        rod(m, (x(a), -2.163, z + 3.418), (x(a), -0.043, z + 4.36), 0.036, GREY)


def posts(m, s):
    for x, g in s["paving"]:
        trim(m, x, 2.825, g - 0.364, 0.139, 1.212, (42, 63, 96), 0.146)
        trim(m, x, 2.834, g + 0.741, 0.154, 0.051, RED, 0.161)


def build(m, key):
    s = STUDY[key]["design"]
    # Preserve roof samples. The old frame follows the service yard.
    axis = s["shell_axis"]
    _, cen, ax = locality(axis)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, axis["a"], axis["b"])
    shell(m, p, s)
    if s["number"] == "C3400":
        service_entry(m, s)
    m.angles.pop()
    w = frame(m, s["a"], s["b"])
    if s["number"] in ("C3371", "C3385"):
        shared_portal(m, w, s)
    elif "portal" in s:
        portal(m, w, s)
        if s["number"] == "C3400":
            trolley_shelter(m, s["sill"])
    else:
        store(m, w, s)
    posts(m, s)
    m.angles.pop()
