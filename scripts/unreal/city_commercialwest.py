"""Commercial Road, Southampton. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swift import (
    BRICK,
    CREAM,
    DARK,
    GREY,
    INK,
    WHITE,
    locality,
    triangle,
)
from old_high import arch
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, panel, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/commercialwest.json").read_bytes())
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
        [*(cen + ax @ np.array([x, -3.047])), 0.106]
        for item in STUDY.values()
        for s in [item["design"]]
        for _, cen, ax in [locality(s)]
        for x, z in s.get("paving", [])
    ]


ALLOY = (183, 184, 181)
SEA = (43, 74, 79)


def oceana(m, p, s):
    g, z = s["ground"], s["sill"] - 0.426

    # Front and rear slabs are on different levels. Anchor both in ODN
    # and sink the foundations below the west end of the sloping pavement.
    def slab(x, y, r, t, h, c=CLAY, role="brick"):
        zone(m, p, (x, y, r, t), g - 3.62, g + h - 0.044, g + h, c, role, 1)

    slab(-20.91, -0.13, 20.91, 7.31, 16.81, ZINC, "paint")
    slab(-26, 7.31, -18.29, 17.92, 17.622)
    slab(-18.29, 7.31, 18.36, 17.92, 16.82, ZINC, "paint")
    slab(18.36, 7.31, 26, 17.92, 17.628)
    slab(-26, 17.92, 26, 33.19, 13.383)
    slab(-23, 33.19, 0, 40, 9.351)
    m.box(-1.526, 12.494, g + 16.523, 13.134, 7.69, 1.659, ZINC, "paint")
    m.box(-5.771, 12.772, g + 17.98, 3.976, 5.712, 0.934, GREY, "paint")
    m.box(-2.694, 19.651, g + 13.195, 8.519, 3.53, 2.545, ZINC, "paint")
    # Sunshades run beyond the glass and wrap both corners.
    for a, b in (
        ((-20.34, 6.23), (-20.34, 0)),
        ((-20.34, 0), (20.34, 0)),
        ((20.34, 0), (20.34, 6.23)),
    ):
        w = frame(m, a, b)
        for j in range(5):
            y = z + 0.405 + j * 3.633
            win(
                m,
                0,
                y,
                w - 0.42,
                2.584 if j == 0 else 1.975,
                round(w / 1.642),
                1,
                ALLOY,
                0.191,
                SEA,
            )
            if j == 4:
                continue
            h = y + 3.496
            trim(m, 0, 0.302, h - 1.515, w + 0.13, 1.569, ALLOY, 0.409)
            trim(m, 0, 0.309, h - 0.709, w + 0.215, 0.024, GREY, 0.079)
            for x in np.linspace(-w / 2 + 0.142, w / 2 - 0.142, round(w / 2.181) + 1):
                trim(m, x, 0.317, h - 1.507, 0.017, 1.533, ZINC, 0.041)
                if j:
                    trim(m, x, 1.052, h - 1.488, 0.039, 0.084, DARK, 1.181)
            if j:
                for d in (0.418, 0.625, 0.821, 1.017):
                    trim(m, 0, d, h - 1.421, w + 0.467, 0.047, ALLOY, 0.148)
        trim(m, 0, 1.624, g + 16.609, w + 2.796, 0.236, ALLOY, 1.795)
        m.angles.pop()
    for i, y in ((-1, 7.414), (1, 7.603)):
        frame(m, (21.737 * i - 3.142, y), (21.737 * i + 3.142, y))
        trim(m, 0, 0.243, g + 17.477, 6.474, 0.174, ALLOY, 0.312)
        for j in range(4):
            win(m, 0, z + 4.569 + j * 3.675, 3.215, 1.736, 2, 1, WHITE, 0.251, SEA)
        trim(m, 0, 0.143, z - 0.357, 4.433, 3.745, DARK, 0.254)
        for j in range(32):
            trim(m, 0, 0.191, z - 0.291 + 0.111 * j, 4.18, 0.103, ZINC, 0.095)
        m.angles.pop()
    for x in (-19.746, -13.124, -6.561, 0, 6.561, 13.124, 19.746):
        trim(m, x, 0.452, z - 0.852, 0.543, 3.942, ALLOY, 0.638)
    for x in (-1.321, 1.321):
        win(m, x, z + 0.119, 2.472, 2.832, 2, 1, DARK, 0.508, GLASS)
    for x in (-1.321, 1.321):
        for offset in (-0.123, 0.123):
            trim(m, x + offset, 0.594, z + 0.811, 0.036, 0.639, ALLOY, 0.145)
    trim(m, 0, 2.285, z + 3.202, 10.678, 0.283, DARK, 2.482)
    trim(m, 0, 2.342, z + 3.387, 10.875, 0.077, ALLOY, 2.613)
    for x in (-4.942, -1.686, 1.686, 4.942):
        rod(m, (x, -2.248, z + 3.464), (x, -0.211, z + 6.073), 0.034, ALLOY)
    sign(m, "OCEANA HOUSE", 0, 0.358, z + 6.887, 11.769, 0.763, DARK)
    for x, h in s["paving"]:
        trim(m, x, 3.123, h - 0.293, 0.134, 1.212, DARK, 0.147)
        trim(m, x, 3.131, h + 0.768, 0.151, 0.062, ALLOY, 0.169)


def coast(m, p, s):
    g, z = s["ground"], s["sill"] - 0.426
    # High point at the rear of the rectangular inset.
    zone(
        m,
        p,
        (-8.85, -0.108, 8.85, 16.152),
        g - 1.11,
        g + 14.881,
        g + 17.863,
        CLAY,
        "brick",
        1,
    )
    for j in range(4):
        y = z + 0.812 + j * 3.674
        for x in (-6.415, 6.415):
            win(m, x, y, 3.266, 1.538, 3, 1, INK, 0.194)
        win(m, 0, z + 0.056 + j * 3.675, 6.445, 3.501, 4, 1, INK, 0.583, SEA)
    for x in (-3.417, 3.417):
        trim(m, x, 0.617, z - 0.423, 0.416, 15.236, CLAY, 0.711, "brick")
        trim(m, x, 0.668, z - 0.274, 0.087, 14.986, DARK, 0.167)
    for x in (-1.641, 0, 1.641):
        trim(m, x, 0.623, z, 0.066, 14.685, DARK, 0.176)
    trim(m, 0, 0.885, g + 14.622, 17.118, 0.263, DARK, 0.995)
    triangle(m, 0, 0.883, g + 14.864, 8.285, 2.776, GREY)
    for x in np.arange(-3.62, 3.71, 0.307):
        trim(m, x, 0.933, g + 14.889, 0.047, 2.511 - 0.648 * abs(x), ZINC, 0.063)
    rod(m, (0, -0.782, g + 17.534), (0, 7.66, g + 17.853), 0.111, ZINC)
    for sg in (-1, 1):
        rod(m, (0, -0.946, g + 17.634), (sg * 4.126, -0.946, g + 14.926), 0.119, ZINC)
        for j in range(9):
            shrub(
                m,
                (3.246 + 0.564 * j) * sg,
                1.201,
                z - 0.276,
                0.456,
                1.095 + 0.124 * np.sin(4 * j),
            )
        trim(m, sg * 5.617, 1.925, z + 0.456, 5.341, 0.049, ZINC, 0.052)
        for j in range(4):
            trim(
                m, sg * (3.014 + 1.736 * j), 1.935, z - 0.276, 0.047, 0.759, ZINC, 0.064
            )


def cadogan(m, p, s):
    z, g = s["sill"] - 0.424, s["ground"]
    zone(
        m, p, (-9, -0.117, 9, 4.262), g - 1.316, g + 8.629, g + 8.794, CLAY, "brick", 1
    )
    zone(
        m,
        p,
        (-9, 4.262, 9, 13.482),
        g - 1.316,
        g + 11.147,
        g + 11.566,
        CLAY,
        "brick",
        1,
    )
    trim(m, 0, 0.318, g + 8.479, 14.789, 0.266, DARK, 0.463)
    trim(m, 0, 0.262, g + 8.219, 14.712, 0.146, CLAY, 0.327, "brick")
    for x in (-5.56, -2.762, 0, 2.762, 5.56):
        trim(m, x, 0.069, z + 0.716, 2.017, 5.437, (92, 55, 44), 0.225, "brick")
        for y in (0.894, 4.023):
            win(m, x, z + y, 1.897, 1.741, 3, 1, ALLOY, 0.254)
            for u in (-0.718, -0.578, -0.438, 0.314, 0.454, 0.594):
                panel(m, x + u, 0.269, z + y, 0.068, 1.674, ZINC)
        arch(m, x, z + 6.152, 2.066, 0.89, 0.213, BRICK, (89, 54, 44), 0.192)
        trim(m, x, 0.277, z + 6.928, 0.215, 0.397, CREAM, 0.359)
        for u in (-0.512, 0.512):
            trim(m, x + u, 0.244, z + 6.141, 0.518, 0.736, CLAY, 0.199, "brick")
            arch(m, x + u, z + 6.161, 0.443, 0.409, 0.27, CLAY, GLASS, 0.095)
    win(m, 0, z + 0.105, 2.275, 2.943, 4, 1, DARK, 0.472)
    trim(m, 0, 1.753, z + 3.011, 3.661, 1.014, IVORY, 1.972)
    sign(m, "CADOGAN", 0, 1.811, z + 3.498, 3.163, 0.587, DARK)
    trim(m, 3.984, 0.234, z + 2.176, 0.347, 0.687, (135, 46, 41), 0.274)


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    {"coast": coast, "oceana": oceana, "cad": cadogan}[s["style"]](m, p, s)
    m.angles.pop()
