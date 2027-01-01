"""Replace the early illustrative overlays at both ends of Briton Street."""

import json
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from match_market import BRICK, CREAM, INK, IRON, METAL, WHITE, doors, glazing, lathe
from port_canal import trim
from precinct_north import frame, logo, panel, rod
from west_bugle import zone

PHONE = "way/53541760"
FRIARY = "way/53541759"
POSH = "way/204733820"
GOLD = "way/183497611"
FOOD = "way/183691879"
KEYS = {PHONE, FRIARY, POSH, GOLD, FOOD}
REPLACE = {FRIARY, POSH, GOLD}
BLUE = (22, 76, 155)
GREY = (77, 82, 82)
BUFF = (167, 133, 98)
STONE = (177, 176, 168)
BROWN = (107, 72, 55)
GREEN = (97, 136, 37)
GLASS = (83, 106, 116)


def balcony(m, x, z, w, d=1.32):
    trim(m, x, d, z, w, 0.145, GREY, d - 0.033)
    for u in np.linspace(x - w / 2 + 0.041, x + w / 2 - 0.041, 4):
        trim(m, u, d - 0.022, z + 0.11, 0.043, 1.063, IRON, 0.041)
    trim(m, x, d, z + 1.15, w, 0.053, METAL, 0.058)
    panel(m, x, d - 0.056, z + 0.167, w - 0.055, 0.94, GLASS, "glass")
    for u in [x - w / 2 + 0.031, x + w / 2 - 0.031]:
        trim(m, u, d, z + 1.145, 0.05, 0.057, METAL, d - 0.217)
        m.poly(
            [
                (u, -d, z + 0.164),
                (u, -0.195, z + 0.164),
                (u, -0.195, z + 1.132),
                (u, -d, z + 1.132),
            ],
            GLASS,
            "glass",
        )


def garden(m, x, z, w, d=1):
    trim(m, x, d, z - 0.631, w, 1.017, BRICK, 0.695, "brick")
    trim(m, x, d + 0.013, z + 0.378, w + 0.037, 0.094, CREAM, 0.725)
    for i, u in enumerate(np.arange(x - w / 2 + 0.192, x + w / 2 - 0.154, 0.354)):
        r = 0.212 + 0.037 * (i % 3)
        h = z + 0.616 + 0.066 * np.sin(i * 2.32)
        lathe(
            m,
            u,
            0.32 - d,
            [(0.083, z + 0.433), (r, h), (0.7 * r, h + 0.171), (0.024, h + 0.247)],
            (58 + i % 4 * 5, 79 + i % 5 * 4, 41),
            6,
        )


def phone(m):
    # Telephone House. The retail unit opposite is on the west of High Street.
    w = frame(m, (-940.4, 269.68), (-946.58, 201.6))
    trim(m, 0, 0.165, 4.91, w, 16.823, BUFF, 0.228, "brick")
    for j in range(15):
        x = -w / 2 + (j + 0.5) * w / 15
        top = 22.66 if j == 14 else (25.48 if j in (0, 1, 2, 9, 10, 13) else 27.02)
        trim(
            m,
            x,
            0.179,
            21.706,
            w / 15,
            top - 21.706,
            GREY if j == 14 else BUFF,
            0.243,
            "brick",
        )
        trim(m, x, 0.35, top, w / 15, 0.135, GREY, 0.382)
        glazing(m, x, 5.686, w / 15 - 0.266, 3.456, 3, METAL, 0.227, 0.82)
        if j in (0, 6, 13):
            doors(m, x, 5.61, 2.622, 3.16, 3, METAL)
        if j in (1, 4, 7, 10, 13):
            trim(m, x, 0.431, 9.67, 3.52, top - 9.71, GREY, 0.312)
            for z in np.arange(9.763, top - 0.12, 0.196):
                trim(m, x, 0.45, z, 3.52, 0.019, IRON, 0.052)
        for f in range(6):
            z = 9.774 + 3.184 * f
            if z + 2.316 > top:
                continue
            if j in (1, 4, 7, 10, 13):
                glazing(m, x, z + 0.375, 3.391, 2.11, 3, WHITE, 0.49, 0)
            elif j % 3 == 2:
                glazing(m, x, z + 0.122, 2.994, 2.364, 3, WHITE, 0.267, 0)
                balcony(m, x, z, 3.628)
            else:
                glazing(m, x - 0.447, z + 0.395, 2.453, 2.089, 3, WHITE, 0.234, 0.817)
                glazing(m, x + 1.59, z + 0.789, 0.837, 1.216, 1, WHITE, 0.239, 0.748)
    trim(m, 0, 1.36, 9.208, w, 0.184, METAL, 1.35)
    for x in np.arange(-w / 2 + 0.48, w / 2, 3.66):
        rod(m, (x, -0.164, 9.908), (x, -1.296, 9.303), 0.028, GREY)
    m.angles.pop()
    w = frame(m, (-923.2, 272.28), (-935.48, 273.38))
    glazing(m, 0, 5.69, w - 0.07, 5.13, 10, GREY, 0.193, 0.59)
    for i in range(5):
        z = 11.027 + 3.003 * i
        glazing(m, 0, z + 0.176, w - 0.168, 2.516, 9, WHITE)
        balcony(m, 0, z, w, 1.184)
        for x in (-3, 3):
            trim(m, x, 1.178, z, 0.065, 3.017, WHITE, 0.081)
    m.angles.pop()


def friary(m):
    p = [(-860.43, 262.1), (-889.24, 264.69), (-893.13, 221.62)]
    for a, b in pairwise(p):
        w = frame(m, a, b)
        trim(m, 0, 0.18, 4.18, w, 14.539, BROWN, 0.21, "brick")
        for f in range(4):
            z = 5.634 + 3.469 * f
            trim(m, 0, 0.214, z, w, 2.014, INK, 0.103)
            count = round(w / 1.524)
            for i in range(count):
                x = (i + 0.5) * w / count - w / 2
                panel(
                    m,
                    x,
                    0.23,
                    z + 0.061,
                    w / count - 0.077,
                    1.882,
                    [(49, 50, 51), (53, 55, 57), (57, 59, 60)][i % 3],
                    "glass",
                )
                trim(m, x - w / count / 2, 0.27, z, 0.047, 2.032, GREY)
            for v in [z - 0.104, z + 2.036]:
                trim(m, 0, 0.389, v, w, 0.127, BROWN, 0.293, "brick")
        trim(m, 0, 0.364, 18.506, w, 0.237, GREY, 0.356)
        if a == p[0]:
            garden(m, 7, 5.04, 11.77, 0.953)
        m.angles.pop()


def posh(m):
    chain = [(-821.89, 283.9), (-797.7, 280.82), (-789.62, 285.59), (-788.03, 302.87)]
    for j, (a, b) in enumerate(pairwise(chain)):
        w = frame(m, a, b)
        z = [4.502, 4.342, 4.324][j]
        trim(m, 0, 0.159, 3.732, w, 9.327, BRICK, 0.235, "brick")
        trim(m, 0, 0.384, 12.952, w + 0.133, 0.17, METAL, 0.349)
        n = [8, 3, 5][j]
        span = [17.791, 7.538, 10.617][j]
        centre = [1.504, 0, 1.409][j]
        for x in np.linspace(
            centre - span / 2 + span / n * 0.5, centre + span / 2 - span / n * 0.5, n
        ):
            glazing(m, x, 9.311, 1.537, 2.017, 1, WHITE, 0.222, 0.663)
            trim(m, x, 0.297, 9.973, 1.598, 0.055, WHITE)
            # Elliptical lintel set over the original rectangular sash.
            for a1, a2 in pairwise(np.linspace(0, np.pi, 11)):
                m.poly(
                    [
                        (x, -0.286, 11.432),
                        (x + 0.931 * np.cos(a1), -0.286, 11.432 + 0.644 * np.sin(a1)),
                        (x + 0.931 * np.cos(a2), -0.286, 11.432 + 0.644 * np.sin(a2)),
                    ],
                    WHITE,
                    "paint",
                )
            trim(m, x, 0.302, 11.328, 1.862, 0.148, WHITE)
        for s in (-1, 1):
            for i in range(9):
                size = 0.573 if i % 2 else 0.883
                trim(
                    m,
                    s * (w - size) / 2,
                    0.278,
                    8.107 + i * 0.537,
                    size,
                    0.469,
                    WHITE,
                    0.148,
                )
        if j == 0:
            trim(m, -3.371, 0.223, z - 0.196, 5.784, 3.83, GREY)
            for a1 in np.arange(z, 7.858, 0.114):
                trim(m, -3.371, 0.271, a1, 5.735, 0.019, METAL)
            for x in (-7.522, -0.695, 6.588):
                trim(m, x, 0.31, 8.59, 0.478, 3.874, BLUE, 0.19)
            trim(m, w / 2 - 2.026, 0.244, z - 0.52, 4.063, 3.9, CREAM, 0.133)
            trim(m, w / 2 - 2.026, 0.362, 7.182, 4.063, 1.023, BLUE, 0.279)
        elif j == 1:
            trim(m, 0, 0.244, z - 0.537, w, 3.963, CREAM, 0.133)
            trim(m, 0, 0.362, 7.148, w, 1.138, BLUE, 0.258)
            glazing(m, 0.323, z + 0.635, 6.749, 2.203, 3, IRON, 0.289, 0)
        else:
            trim(m, 0, 0.251, z - 0.58, w, 4.421, WHITE, 0.17)
            trim(m, -4.958, 0.279, z - 0.573, 7.474, 3.987, CREAM, 0.151)
            trim(m, -4.958, 0.368, 7.145, 7.474, 1.142, BLUE, 0.245)
            glazing(m, -3.869, z + 0.667, 4.286, 2.096, 2, IRON, 0.293, 0)
            doors(m, -6.611, z, 1.064, 2.771, 1)
            doors(m, 4.534, z, 1.826, 2.503, 2, BLUE)
            for a1, a2 in pairwise(np.linspace(0, np.pi, 13)):

                def curve(a3, z=z):
                    return (
                        4.534 + 1.022 * np.cos(a3),
                        -0.329,
                        z + 2.474 + 0.969 * np.sin(a3),
                    )

                m.poly(
                    [(4.534, -0.317, z + 2.469), curve(a1), curve(a2)], GLASS, "glass"
                )
                rod(m, curve(a1), curve(a2), 0.068, BLUE)
            logo(m, "POSH", 0.882, 0.36, 7.243, 3.496, 0.957, INK, None)
            for i, c in enumerate("POSH"):
                logo(m, c, -7.371, 0.307, 12.136 - i * 0.966, 1.272, 0.924, WHITE, None)
            for i, text in enumerate(["Finest", "Indian", "Cuisine"]):
                logo(
                    m, text, -5.54, 0.281, 11.765 - i * 0.916, 2.575, 0.576, WHITE, None
                )
        m.angles.pop()


def goldsmiths(m):
    w = frame(m, (-938.3, 295.48), (-914.09, 293.39))
    trim(m, 0, 0.185, 5.014, w, 9.966, BRICK, 0.249, "brick")
    trim(m, 0, 0.196, 14.951, w, 11.56, BUFF, 0.245, "brick")
    trim(m, 0, 0.29, 14.892, w, 0.136, CREAM, 0.227)
    for x in [-9.738, -5.969, -2.035, 5.63, 9.57]:
        trim(m, x, 0.329, 15.226, 2.613, 11.177, WHITE, 0.219)
        for f in range(7):
            z = 5.866 + f * 3.056
            glazing(
                m,
                x,
                z + 0.828,
                1.318,
                1.576,
                2,
                WHITE,
                0.236 if f < 3 else 0.378,
                0.697,
            )
            if f >= 3:
                trim(m, x, 0.577, z + 2.449, 1.669, 0.146, GREY, 0.282)
    trim(m, 1.821, 0.342, 5.563, 3.595, 21.067, GREY, 0.185)
    for f in range(7):
        z = 5.779 + f * 3.061
        glazing(m, 1.821, z + 0.175, 3.422, 2.475, 3, IRON, 0.408, 0.789)
        balcony(m, 1.821, z, 3.746, 1.362)
    for x in [0.026, 3.616]:
        trim(m, x, 1.391, 5.556, 0.127, 21.576, IRON, 0.146)
    trim(m, 0, 0.781, 26.665, w, 0.259, GREY, 0.948)
    glazing(m, 0, 26.96, w - 0.88, 0.732, 20, IRON, 0.21, 0)
    trim(m, 0, 1.028, 27.826, w + 0.487, 0.206, METAL, 1.189)
    garden(m, -6.506, 5.767, 10.625, 1.257)
    m.angles.pop()
    w = frame(m, (-939.74, 311), (-940.66, 298.38))
    for i in range(7):
        z = 5.84 + i * 3.054
        trim(m, 0, 0.179, z - 0.31, w, 3.054, BRICK if i < 3 else BUFF, 0.232, "brick")
        for x in [-4, 0, 4]:
            glazing(m, x, z + 0.795, 1.36, 1.705, 2, WHITE)
    m.angles.pop()
    # Continuous quarter-circle gallery on the concave footprint corner.
    centre = np.array([-938.11, 298.07])

    def point(a, r, z):
        return (*list(centre + r * np.array([-np.cos(a), -np.sin(a)])), z)

    angles = np.linspace(-0.101, np.pi * 0.5 - 0.081, 10)
    for j in range(7):
        z = 5.72 + j * 3.07
        for a, b in pairwise(angles):
            for r, c, h, role in [
                (3.504, GREY, 0.155, "paint"),
                (3.464, GLASS, 1.153, "glass"),
                (2.087, GLASS, 2.917, "glass"),
            ]:
                bottom = z + (0.167 if h > 1 else 0)
                m.poly(
                    [
                        point(a, r, bottom),
                        point(b, r, bottom),
                        point(b, r, z + h),
                        point(a, r, z + h),
                    ],
                    c,
                    role,
                )
            m.poly(
                [
                    point(a, 3.504, z + 0.15),
                    point(b, 3.504, z + 0.15),
                    point(b, 1.22, z + 0.15),
                    point(a, 1.22, z + 0.15),
                ],
                GREY,
                "plain",
            )
            m.poly(
                [
                    point(a, 1.22, z),
                    point(b, 1.22, z),
                    point(b, 3.504, z),
                    point(a, 3.504, z),
                ],
                GREY,
                "plain",
            )
            for u in [0.713, 1.151]:
                rod(m, point(a, 3.501, z + u), point(b, 3.501, z + u), 0.034, METAL)
            rod(m, point(a, 2.11, z), point(a, 2.11, z + 3.053), 0.044, IRON)
    for a in angles[::3]:
        rod(m, point(a, 3.469, 5.29), point(a, 3.469, 27.581), 0.112, GREY, 8)


def coop(m):
    p = [(-958.12, 276.07), (-957.34, 288.66), (-955.32, 320.98)]
    for k, (a, b) in enumerate(pairwise(p)):
        w = frame(m, a, b)
        count = [3, 8][k]
        cell = w / count
        for j in range(count):
            x = (j + 0.5) * cell - w / 2
            idx = j + 3 * k
            top = [
                24.641,
                24.641,
                24.641,
                22.52,
                22.52,
                21.229,
                21.229,
                21.229,
                23.877,
                23.877,
                23.877,
            ][idx]
            c = [
                WHITE,
                BUFF,
                GREY,
                WHITE,
                BUFF,
                GREY,
                WHITE,
                BRICK,
                WHITE,
                BRICK,
                CREAM,
            ][idx]
            trim(
                m,
                x,
                0.203,
                5.126,
                cell,
                top - 5.126,
                c,
                0.29,
                "paint" if c in [WHITE, GREY, CREAM] else "brick",
            )
            trim(m, x, 0.581, top, cell, 0.134, IRON, 0.519)
            glazing(m, x, 5.866, cell - 0.453, 3.142, 3, IRON, 0.239, 0.797)
            for i in range(5):
                z = 9.673 + i * 3.012
                if z + 2.422 > top:
                    continue
                if idx in [0, 3, 6]:
                    trim(m, x, 0.751, z + 0.759, 2.09, 1.433, INK, 0.651)
                    glazing(m, x, z + 0.838, 1.878, 1.193, 1, GREY, 0.762, 0)
                else:
                    glazing(m, x, z + 0.137, 2.724, 2.465, 3, GREY, 0.274, 0.83)
                    if idx != 7:
                        balcony(m, x, z, 3.112)
        if k == 0:
            trim(m, 0, 0.493, 8.709, w, 0.608, GREEN, 0.344)
            trim(m, 0, 1.133, 9.367, w, 0.141, WHITE, 1.063)
            logo(m, "The co-operative food", 0.045, 0.51, 9.013, 6.31, 0.544, INK, None)
            doors(m, 2.116, 5.751, 2.886, 2.945, 3)
            for x in [-3.75, -2.257]:
                rod(m, (x, -1.576, 5.429), (x, -1.576, 6.477), 0.037, METAL)
                rod(m, (x, -0.624, 5.429), (x, -0.624, 6.477), 0.037, METAL)
                rod(m, (x, -0.624, 6.477), (x, -1.576, 6.477), 0.037, METAL)
        else:
            trim(m, -8.069, 0.493, 8.709, 16.138, 0.608, GREEN, 0.344)
            trim(m, -8.069, 1.133, 9.367, 16.138, 0.141, WHITE, 1.063)
            logo(m, "The co-operative food", -8.228, 0.51, 9.013, 6.31, 0.54, INK, None)
        m.angles.pop()


def body(m, key):
    # Native v2 spandrels, balconies and fascia protruded through all three
    # frontages. Preserve their full surveyed footprints on the replacement.
    report = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    q = np.array(next(r["outline"][0] for r in report["extension"] if r["id"] == key))
    poly = sh.Polygon(q)
    if key == FRIARY:
        # Four office bands and a setback roof with plant in the centre.
        top = 18.637
        zone(m, poly, (-900, 210, -850, 270), 2.924, top, top, BROWN)
        upper = poly.buffer(-1.644, join_style=2).intersection(
            sh.Polygon([(-886.938, 264), (-890.807, 220.5), (-850, 211), (-850, 265)])
        )
        zone(
            m, upper, (-900, 210, -850, 270), top - 0.037, 22.469, 22.469, (78, 67, 62)
        )
        m.angles.append((-0.089, -876.235, 241.788))
        m.box(0, 0, 22.432, 8.045, 22.284, 3.282, GREY, "paint")
        for x in [-4.031, 4.031]:
            for z in np.arange(22.943, 25.685, 0.319):
                m.box(x, 0, z, 0.11, 19.96, 0.063, METAL, "paint")
        m.angles.pop()
        for a, b in pairwise(list(upper.exterior.coords)):
            if not upper.exterior.is_ccw:
                a, b = b, a
            w = frame(m, a, b)
            trim(m, 0, 0.158, 18.758, w, 3.554, (77, 69, 65), 0.234)
            for x in np.linspace(-w * 0.5 + 0.08, w * 0.5 - 0.08, round(w / 0.682)):
                trim(m, x, 0.213, 18.773, 0.048, 3.547, IRON, 0.075)
            trim(m, 0, 0.303, 22.337, w, 0.144, IRON, 0.318)
            m.angles.pop()
        for i in [2, 3]:
            w = frame(m, q[i], q[i + 1])
            for floor in range(4):
                z = 5.634 + 3.469 * floor
                count = round(w / 1.52)
                for j in range(count):
                    x = (j + 0.5) * w / count - w / 2
                    panel(
                        m, x, 0.099, z, w / count - 0.054, 1.872, (52, 56, 57), "glass"
                    )
                trim(m, 0, 0.302, z - 0.089, w, 0.107, BROWN, 0.322, "brick")
            m.angles.pop()
    elif key == POSH:
        zone(m, poly, (-825, 275, -780, 317), 2.55, 13.051, 13.051, BRICK)
        m.angles.append((-0.082, -796.64, 294.228))
        m.box(0, 0, 13.027, 10.19, 8.515, 2.667, BRICK, "brick")
        m.box(0, 0, 15.668, 10.52, 8.82, 0.151, GREY, "plain")
        for x in [-3.322, 0, 3.322]:
            glazing(m, x, 14.024, 2.63, 0.927, 2, WHITE, 4.416, 0)
        m.angles.pop()
        for i in [1, 2]:
            w = frame(m, q[i], q[i + 1])
            for x in np.linspace(-w * 0.5 + 1.98, w * 0.5 - 1.98, 7):
                glazing(m, x, 8.946, 1.962, 1.635, 2, WHITE, 0.176, 0.652)
                trim(m, x, 0.238, 8.716, 2.183, 0.141, WHITE)
            trim(m, 0, 0.292, 12.913, w, 0.137, GREY, 0.321)
            doors(m, -5.324, 4.61, 2.198, 2.711, 2)
            m.angles.pop()
    else:
        zone(m, poly, (-945, 290, -910, 315), 4.024, 27.863, 27.863, BRICK)
        m.angles.append((-0.084, -930.289, 303.536))
        m.box(0, 0, 27.845, 11.895, 8.195, 0.943, GREY, "plain")
        m.angles.pop()
        for i in [2, 3, 5, 6, 7, 8]:
            w = frame(m, q[i], q[i + 1])
            trim(m, 0, 0.124, 14.912, w, 12.279, BUFF, 0.167, "brick")
            trim(m, 0, 0.294, 26.763, w, 0.156, CREAM, 0.307)
            trim(m, 0, 0.365, 27.729, w, 0.171, GREY, 0.387)
            cols = max(1, round(w / 3.455))
            for j in range(cols):
                x = (j + 0.5) * w / cols - w * 0.5
                for f in range(7):
                    glazing(
                        m,
                        x,
                        6.576 + f * 3.052,
                        min(1.643, w * 0.662),
                        1.695,
                        2,
                        WHITE,
                        0.196,
                        0.727,
                    )
            if i in [6, 8]:
                doors(m, 0, 5.942, 2.187, 2.436, 2, IRON)
            m.angles.pop()


def build(m, key):
    if key in REPLACE:
        body(m, key)
    {PHONE: phone, FRIARY: friary, POSH: posh, GOLD: goldsmiths, FOOD: coop}[key](m)


def blockers():
    """Block the low planters, steel gallery posts and Sheffield stands."""
    points = []
    for a, b, offsets, d in [
        ((-938.3, 295.48), (-914.09, 293.39), np.arange(-11.54, -1, 0.535), 0.957),
        ((-860.43, 262.1), (-889.24, 264.69), np.arange(1.366, 12.782, 0.533), 0.663),
        ((-958.12, 276.07), (-957.34, 288.66), [-3.75, -2.257], 1.107),
    ]:
        u = np.subtract(b, a)
        u /= np.linalg.norm(u)
        for x in offsets:
            p = np.mean([a, b], axis=0) + x * u + np.array([u[1], -u[0]]) * d
            points.append((*p, 0.357))
    for a1 in np.linspace(-0.101, np.pi * 0.5 - 0.081, 4):
        points.append(
            (-938.11 - 3.469 * np.cos(a1), 298.07 - 3.469 * np.sin(a1), 0.194)
        )
    return points
