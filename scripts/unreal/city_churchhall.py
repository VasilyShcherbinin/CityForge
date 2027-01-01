"""Church Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swift import (
    DARK,
    INK,
    SLATE,
    WHITE,
    locality,
    triangle,
)
from old_high import arch
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/churchhall.json").read_bytes())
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


STONE = (133, 129, 115)
DOVE = (174, 163, 143)
WOOD = (77, 50, 44)
LAMP = (181, 159, 111)


def blockers():
    out = []
    for item in STUDY.values():
        s = item["design"]
        _, cen, ax = locality(s)
        if s["style"] == "church":
            pts = [
                (-20.297, y, 0.183)
                for y in np.arange(-3.213, 24.433, 0.401)
                if abs(y - 4.581) > 1.29
            ]
        else:
            pts = [(17.213, y, 0.19) for y in np.arange(-6.413, 8.789, 0.406)]
            pts.extend([(16.714, 9.754, 0.168), (17.653, 1.774, 0.135)])
        out.extend([[*(cen + ax @ np.array([x, y])), r] for x, y, r in pts])
    return out


def pointed(m, x, z, w, h, r, depth, colour, edge):
    # Two concave curves meeting at the crown. Straight quoins terminate
    # at the springing line, then alternate voussoirs close the head.
    trim(m, x, depth, z, w, h, colour, 0.176)
    for sg in (-1, 1):
        trim(m, x + sg * (w * 0.5 + 0.066), depth + 0.014, z, 0.132, h, edge, 0.219)

        def pt(t, o=0, sg=sg):
            return (
                x + sg * (w * 0.5 + o) * (1 - t * t),
                -depth - 0.012,
                z + h + t * (r + o),
            )

        for i in range(8):
            a, b = i / 8, (i + 1) / 8
            m.poly([(x, -depth, z + h), pt(a), pt(b)], colour, "paint")
            m.poly(
                [pt(a), pt(b), pt(b, 0.143), pt(a, 0.143)],
                edge if i % 2 else DOVE,
                "paint",
            )


def lancet(m, x, z, w, h, cols=3):
    rise = w * 0.471
    pointed(m, x, z, w, h - rise, rise, 0.147, INK, DOVE)
    for i in range(cols):
        u = x + ((i + 0.5) / cols - 0.5) * w
        pointed(
            m,
            u,
            z + 0.055,
            w / cols - 0.17,
            h - rise - 0.249,
            w / cols * 0.517,
            0.201,
            GLASS,
            DOVE,
        )
    trim(m, x, 0.274, z - 0.146, w + 0.428, 0.16, IVORY, 0.382)
    if w > 1.328:
        r = w * 0.12
        for s, c, d in ((1, DOVE, 0.203), (0.718, INK, 0.223)):
            m.poly(
                [
                    (
                        x + r * s * np.cos(t),
                        -d,
                        z + h - rise * 0.524 + r * s * np.sin(t),
                    )
                    for t in np.arange(18) * np.pi / 9
                ],
                c,
                "paint",
            )


def cross(m, x, y, z):
    m.box(x, y, z - 0.061, 0.106, 0.134, 0.937, DOVE, "paint")
    m.box(x, y, z + 0.511, 0.513, 0.138, 0.109, DOVE, "paint")


def church(m, p, g):
    def roof(x, y, r, t, e, h, axis=0):
        zone(m, p, (x, y, r, t), g - 1.174, g + e, g + h, STONE, "brick", axis)

    # Narrow north aisle, nave, lower chancel, broad south aisle and
    # chapel. The intended NW tower stops at aisle level.
    roof(-9.096, -0.108, 0.576, 19.743, 8.694, 14.956)
    roof(-8.263, 19.743, -0.24, 29.654, 7.214, 12.593)
    roof(-12.127, -0.067, -9.096, 11.262, 4.371, 5.137)
    roof(-14.641, 0.885, -12.127, 11.262, 3.92, 4.113)
    roof(-14.67, 2.521, -9.867, 6.679, 3.216, 6.295, 1)
    roof(-12.43, 11.262, -9.096, 19.743, 5.867, 11.192, 1)
    roof(-12.474, 19.743, -8.263, 25.556, 5.412, 6.32)
    roof(0.576, -0.107, 8.263, 18.49, 4.316, 7.96)
    roof(8.263, -0.117, 12.197, 18.49, 3.513, 5.169, 1)
    roof(0.576, 18.49, 5.997, 19.743, 7.862, 8.674)
    roof(-0.24, 19.743, 5.997, 29.727, 7.389, 11.348)
    roof(5.997, 18.49, 11.164, 26.12, 5.328, 8.196, 1)
    # Broad west window and two aisles
    lancet(m, -4.291, g + 2.313, 4.412, 8.125, 4)
    for x in (1.726, 5.256):
        lancet(m, x, g + 1.377, 1.847, 3.157)
    cross(m, -4.216, 0.082, g + 14.895)
    cross(m, -4.176, 29.491, g + 12.484)

    frame(m, (-0.321, 29.494), (-8.262, 29.494))
    lancet(m, 0, g + 2.159, 4.773, 7.824, 5)
    m.angles.pop()
    frame(m, (-9.112, 19.696), (-9.112, 0))
    for u in (-7.41, -2.521, 2.417, 7.204):
        lancet(m, u, g + 5.518, 2.411, 2.926)
    m.angles.pop()
    frame(m, (-12.257, 20.13), (-12.257, 11.272))
    lancet(m, 0, g + 1.743, 3.214, 6.341)
    m.angles.pop()
    frame(m, (-14.445, 6.743), (-14.445, 2.431))
    pointed(m, 0, g + 0.073, 1.796, 2.127, 1.035, 0.286, WOOD, IVORY)
    trim(m, 0, 0.329, g + 0.146, 0.053, 2.963, INK, 0.133)
    trim(m, 0, 0.545, g + 3.591, 0.123, 0.697, DARK, 0.738)
    trim(m, 0, 0.648, g + 3.329, 0.432, 0.465, LAMP, 0.364)
    trim(m, 0, 0.693, g + 3.778, 0.496, 0.079, DARK, 0.481)
    cross(m, 0, 0.042, g + 6.227)
    m.angles.pop()

    # Iron fence and blue board seen from Swift Road.
    frame(m, (-20.297, 16.551), (-20.297, -7.389))
    for i in (-1, 1):
        x = i * 6.127
        trim(m, x, 0.083, g - 0.363, 9.614, 0.976, STONE, 0.239, "brick")
        trim(m, x, 0.134, g + 0.581, 9.712, 0.118, DOVE, 0.327)
        trim(m, x, 0.033, g + 1.293, 9.643, 0.044, DARK, 0.054)
        for u in np.arange(-4.71, 4.72, 0.244):
            trim(m, x + u, 0.061, g + 0.682, 0.031, 0.749, INK, 0.047)
        trim(m, i * 1.39, 0.193, g - 0.314, 0.456, 1.945, STONE, 0.429, "brick")
        trim(m, i * 1.39, 0.248, g + 1.601, 0.578, 0.167, DOVE, 0.551)
    for x in (-4.303, -2.177):
        trim(m, x, 0.162, g + 0.617, 0.078, 1.947, DARK, 0.099)
    trim(m, -3.231, 0.217, g + 1.563, 2.464, 1.133, (33, 57, 95), 0.158)
    sign(m, "St Mark's Church", -3.231, 0.234, g + 2.405, 2.114, 0.193, IVORY)
    for row in range(4):
        trim(
            m,
            -3.502,
            0.238,
            g + 1.711 + 0.137 * row,
            1.172 + 0.247 * np.sin(row),
            0.029,
            IVORY,
            0.023,
        )
    m.angles.pop()

    for i in range(13):
        shrub(
            m,
            -17.134 + 0.487 * np.cos(i * 0.726),
            -0.738 - 0.236 * np.sin(i * 0.645),
            g - 0.182 + i * 0.325,
            1.184 - i * 0.058,
            1.617,
        )
    frame(m, (-11.633, 25.113), (-11.633, 20.117))
    lancet(m, -0.594, g + 2.051, 0.657, 1.253, 1)
    trim(m, 0, 0.153, g + 0.328, 4.929, 0.142, DOVE, 0.238)
    m.angles.pop()
    for x, y in (
        (-12.246, 11.568),
        (-12.246, 19.779),
        (-14.469, 2.639),
        (-14.469, 6.483),
    ):
        for i in range(3):
            m.box(
                x - 0.163 + 0.075 * i,
                y,
                g + 0.101 + 1.133 * i,
                0.711 - 0.142 * i,
                0.411,
                1.195,
                STONE,
                "brick",
            )
    frame(m, (-14.446, 11.224), (-14.446, 6.746))
    trim(m, 0, 0.138, g + 0.424, 4.531, 0.147, DOVE, 0.219)
    trim(m, 0, 0.151, g + 3.776, 4.574, 0.109, DARK, 0.188)
    m.angles.pop()
    # Four narrow stained lights in the polygonal chapel.
    for a, b in pairwise(list(p.exterior.coords)[8:13]):
        span = frame(m, a, b)
        if span > 1.416:
            lancet(m, 0, g + 1.543, 0.732, 2.876, 1)
        m.angles.pop()
    frame(m, (8.219, 7.031), (8.219, 18.491))
    for u in (-3.672, 0, 3.672):
        lancet(m, u, g + 1.251, 1.773, 2.613, 2)
    m.angles.pop()


def school(m, p, g):
    # Main hall and classroom ranges run across the plot. East end
    # returns to a low modern entrance beside the old red door.
    def block(x, y, r, t, e, h, axis=1, colour=CLAY):
        zone(m, p, (x, y, r, t), g - 1.215, g + e, g + h, colour, "brick", axis)

    block(-23.337, -6.643, -12.387, 19.294, 4.122, 7.929, 0)
    block(-12.387, -0.124, 12.555, 7.773, 4.219, 8.413)
    block(-12.387, 7.773, 8.314, 15.143, 4.131, 7.851)
    block(8.314, 7.773, 12.588, 15.143, 3.426, 3.707, 1, (187, 159, 114))
    frame(m, (12.422, 0.075), (12.422, 7.617))
    trim(m, 0, 0.158, g + 0.186, 7.618, 0.281, (92, 65, 59), 0.19, "brick")
    for x, w in ((-1.652, 0.907), (0, 1.816), (1.652, 0.907)):
        win(m, x, g + 1.68, w, 2.161, 2 if x == 0 else 1, 1, IVORY, 0.194)
        trim(m, x, 0.223, g + 3.051, w, 0.062, IVORY, 0.115)
        trim(m, x, 0.247, g + 1.462, w + 0.245, 0.209, LIMESTONE, 0.394)
        trim(m, x, 0.212, g + 3.892, w + 0.229, 0.138, (91, 51, 44), 0.324, "brick")
    pointed(m, 0, g + 4.018, 1.766, 0.276, 1.172, 0.173, GLASS, CLAY)
    trim(m, 0, 0.218, g + 4.417, 1.409, 0.059, IVORY, 0.096)
    for x in (-0.367, 0, 0.367):
        trim(m, x, 0.228, g + 4.038, 0.063, 1.058 - 0.630 * abs(x), IVORY, 0.104)
    for sg in (-1, 1):
        rod(m, (0, -0.149, g + 8.541), (sg * 3.914, -0.149, g + 4.225), 0.128, CLAY)
        trim(m, sg * 3.289, 0.229, g + 0.052, 0.444, 3.967, CLAY, 0.326, "brick")
    trim(m, 0, 0.296, g + 7.998, 0.091, 0.929, DARK, 0.143)
    trim(m, 0, 0.341, g + 8.571, 0.317, 0.074, DARK, 0.187)
    triangle(m, 0, 0.159, g + 6.411, 1.486, 0.913, IVORY)
    # Pointed red door porch at foot of main gable
    u = 3.141
    trim(m, u, 0.553, g - 0.348, 2.494, 3.409, CLAY, 0.707, "brick")
    triangle(m, u, 0.575, g + 2.953, 2.752, 1.657, CLAY)
    trim(m, u, 0.619, g + 0.032, 1.496, 2.342, (113, 38, 42), 0.209)
    win(m, u, g + 2.47, 1.454, 0.356, 4, 1, IVORY, 0.682)
    arch(m, u, g + 2.871, 1.646, 0.203, 0.719, CLAY, IVORY)
    m.angles.pop()
    # Cream lobby and sign with roof silhouettes.
    frame(m, (12.417, 7.873), (12.417, 14.884))
    win(m, 0, g + 0.086, 2.151, 2.193, 2, 3, WHITE, 0.193)
    trim(m, 0, 0.25, g + 2.331, 2.751, 0.816, INK, 0.339)
    sign(m, "Woolston", 0, 0.302, g + 2.878, 2.228, 0.284, WHITE)
    sign(m, "Community Centre", 0, 0.303, g + 2.572, 2.496, 0.243, WHITE)
    for x, y in ((-0.441, 0.735), (0.577, 0.486)):
        triangle(m, x, 0.251, g + 3.129, 1.322, y, INK)
    m.angles.pop()
    frame(m, (12.383, 14.935), (8.328, 14.935))
    win(m, 0, g + 1.257, 2.044, 1.247, 3, 1, WHITE, 0.153)
    trim(m, 0, 0.241, g + 3.357, 4.113, 0.144, DARK, 0.271)
    m.angles.pop()
    frame(m, (8.216, 14.934), (-13.206, 14.934))
    for x in (-7.179, -2.382, 2.382, 7.179):
        win(m, x, g + 1.473, 2.517, 2.343, 3, 2, IVORY, 0.183)
        for u in (-1.928, 1.928):
            trim(m, x + u, 0.223, g + 0.12, 0.364, 4.077, CLAY, 0.425, "brick")
        trim(m, x, 0.214, g + 1.308, 2.816, 0.159, DOVE, 0.431)
    m.angles.pop()
    frame(m, (-13.331, 19.168), (-22.995, 19.168))
    win(m, 0, g + 1.353, 2.955, 2.217, 3, 2, WHITE, 0.151)
    pointed(m, 0, g + 3.977, 1.681, 0.396, 1.114, 0.181, GLASS, CLAY)
    for x in (-3.474, 3.474):
        win(m, x, g + 1.354, 1.493, 2.161, 2, 2, WHITE, 0.154)
    m.angles.pop()
    frame(m, (-12.354, -6.289), (-12.354, 0.102))
    win(m, 0, g + 1.66, 2.366, 1.962, 3, 2, WHITE, 0.156)
    m.angles.pop()
    # Low brick boundary, bus flag and pollarded trunks.
    frame(m, (17.213, -6.412), (17.213, 8.914))
    trim(m, 0, 0.118, g - 0.571, 15.319, 1.427, (98, 64, 51), 0.242, "brick")
    trim(m, 0, 0.161, g + 0.844, 15.322, 0.129, CLAY, 0.324, "brick")
    for x in (-6.116, -2.573, 2.107, 6.473):
        rod(
            m, (x, 0.541, g - 0.271), (x + 0.143, 0.535, g + 3.694), 0.179, (78, 64, 49)
        )
        for j in range(4):
            u = x + 0.196 + 0.314 * np.sin(1.622 * j)
            rod(
                m,
                (x + 0.143, 0.535, g + 3.426),
                (u, 0.535 + 0.314 * np.cos(1.622 * j), g + 4.066),
                0.108,
                (78, 64, 49),
            )
            shrub(m, u, -0.534, g + 3.838, 0.245, 0.386 + 0.148 * np.cos(j * 1.75))
    trim(m, 0.523, 0.461, g - 0.322, 0.077, 3.588, DARK, 0.094)
    trim(m, 0.523, 0.496, g + 2.587, 0.642, 0.854, IVORY, 0.135)
    trim(m, 0.523, 0.522, g + 3.019, 0.635, 0.091, (129, 45, 46), 0.097)
    trim(m, 0.523, 0.553, g + 0.887, 0.392, 1.065, DARK, 0.218)
    trim(m, 0.523, 0.559, g + 0.988, 0.345, 0.899, IVORY, 0.097)
    trim(m, 8.491, -0.441, g - 0.293, 0.176, 1.094, (193, 146, 42), 0.177)
    m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    start = len(m.parts["tile"])
    {"church": church, "hall": school}[s["style"]](m, p, s["ground"])
    if s["style"] == "church":
        roofs = m.parts["tile"]
        roofs[start:] = [(tri, SLATE) for tri, _ in roofs[start:]]
    m.angles.pop()
