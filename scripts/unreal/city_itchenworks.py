"""Itchen Works at Spitfire Quay. ENU and 7 May 2024 section heights ODN."""

import json
import math
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from old_holyrood import beam
from port_harbour import opening
from precinct_north import frame, logo
from special_sites import Site
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/itchenworks.json").read_bytes())
KEYS = REPLACE = set(STUDY)
WALL = (171, 175, 172)
SHEET = (121, 126, 122)
IRON = (83, 84, 87)
TOP = (161, 162, 157)
OLD = (113, 109, 100)
SHADE = (57, 60, 62)
LIGHT = (210, 213, 203)
GLASS = (54, 75, 79)
BRICK = (146, 93, 65)
YELLOW = (202, 148, 42)
BASE = (521.14, 885.01)
ANGLE = -0.21793
# Sections through the central roof, stations along the works axis.
NORTHLIGHTS = [
    (-0.02, 12.806),
    (14.87, 18.912),
    (17.106, 13.745),
    (30.28, 19.019),
    (31.312, 16.363),
    (43.85, 22.251),
    (45.585, 16.908),
    (56.857, 22.116),
    (58.743, 16.885),
    (70.155, 22.118),
    (72.04, 17.084),
    (79.515, 19.627),
    (85.759, 13.612),
    (98.301, 18.872),
    (101.563, 13.842),
    (113.692, 18.928),
]


def dock(m, x, z, w, h):
    m.box(x, -0.073, z - 0.23, w + 0.368, 0.229, h + 0.439, SHADE)
    m.box(x, -0.21, z - 0.105, w, 0.152, h + 0.141, (115, 119, 121))
    for i in range(1, round(h / 0.194)):
        m.box(x, -0.298, z + i * 0.194, w, 0.029, 0.022, IRON)
    for s in [-1, 1]:
        m.pole(x + s * (w / 2 + 0.221), -0.597, 0.084, z - 0.292, z + 0.894, YELLOW)
        m.pole(x + s * (w / 2 + 0.221), -0.597, 0.089, z + 0.578, z + 0.747, SHADE)
    m.box(x, -0.184, z + h + 0.51, 0.646, 0.392, 0.117, LIGHT)


def glazing(m, x, z, w):
    opening(m, x, 0.21, z, w, 1.406, max(2, round(w / 1.25)), 2, SHADE, GLASS)


def nameboard(m, x, d, z, w):
    m.box(x, -d, z - w * 0.262, w, 0.17, w * 0.524, (42, 42, 47))
    gold = (222, 180, 69)
    logo(
        m, "SIVA GROUP", x, d + 0.124, z - w * 0.075, w * 0.772, w * 0.113, LIGHT, None
    )
    for off in (-0.018, 0.018):
        m.ring(x + off * w, -d - 0.109, z + w * 0.098, w * 0.058, w * 0.068, gold, 28)


def hall(m, plan):
    # Independent profiles of the north lights on the central works.
    for (y, a), (t, b) in pairwise(NORTHLIGHTS):

        def point(x, h, a=a, b=b, y=y, t=t):
            return (x, h, a + (b - a) * (h - y) / (t - y))

        span = plan.intersection(sh.box(-0.809, y, 61.023, t))
        for part in sh.get_parts(span):
            part = sh.orient_polygons(part)
            for u, v in pairwise(part.exterior.coords):
                m.poly([(*u, 1.58), (*v, 1.58), point(*v), point(*u)], WALL, "paint")
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
                p = sh.orient_polygons(tri).exterior.coords
                m.poly(
                    [point(*q) for q in p[:3]],
                    SHEET if b > a else GLASS,
                    "paint" if b > a else "glass",
                )
        for x in np.arange(0.21, 60.7, 3.173):
            beam(m, point(x, y), point(x, t), 0.045, LIGHT if b < a else OLD)
        beam(m, point(-0.737, y), point(60.896, y), 0.081, SHADE)
    # Tall process bay and roof plant on the south end of the main shed.
    prism(
        m,
        sh.box(0.518, 0.107, 15.486, 30.746),
        1.651,
        21.387,
        WALL,
        "paint",
        1,
        15.417,
        0.129,
        TOP,
    )
    m.box(47.52, 3.956, 2.418, 13.871, 7.969, 19.875, SHADE, "paint")
    for u in np.linspace(40.761, 54.327, 38):
        m.box(u, -0.066, 3.879, 0.102, 0.107, 18.286, IRON)
    nameboard(m, 47.52, 0.155, 17.231, 8.668)
    for u in (21.691, 31.184):
        dock(m, u, 3.339, 5.12, 5.118)
    for u in (3.215, 10.341):
        glazing(m, u, 5.147, 5.706)
    # North extension tied to the measured ridge. The outer wall stays
    # just inside the inner edge of the surveyed service carriageway.
    # prism clips gable halves in local +/-100 m. Rebase about the
    # ridge so the wall reaches the far loading door at station 105.
    m.angles.append((0, 0, 96.176))
    prism(
        m,
        sh.box(-22.407, 77.817 - 96.176, 2.412, 113.512 - 96.176),
        1.592,
        24.754,
        LIGHT,
        "paint",
        1,
        0,
        0.119,
        TOP,
    )
    m.angles.pop()
    m.angles.append((-math.pi / 2, -22.412, 95.661))
    for z in np.arange(4.623, 22.417, 1.061):
        m.box(0, -0.043, z, 34.49, 0.059, 0.036, WALL)
    m.box(0, -0.072, 2.021, 34.51, 0.175, 2.262, BRICK, "brick")
    nameboard(m, 7.36, 0.199, 17.518, 13.432)
    dock(m, -9.003, 3.161, 5.823, 6.879)
    m.box(-4.675, -0.113, 3.018, 1.225, 0.195, 2.499, IRON)
    for u in np.linspace(2.436, 9.227, 5):
        m.box(u, -0.964, 3.033, 1.559, 1.467, 1.998, WALL)
        m.box(u, -1.715, 3.181, 1.369, 0.082, 1.668, IRON)
        m.ring(u, -1.833, 4.036, 0.527, 0.591, LIGHT, 16)
    m.angles.pop()
    # Low ribbed return at the former aircraft works and its entrance.
    prism(
        m,
        plan.intersection(sh.box(-26, -1, -22.23, 55)),
        1.767,
        13.452,
        SHADE,
        "paint",
        roof=OLD,
    )
    prism(
        m,
        sh.box(-22.297, 3.303, -0.319, 51.562),
        1.659,
        14.733,
        SHADE,
        "paint",
        0,
        -14.974,
        0.101,
        OLD,
    )
    # The front projects 2.12 m farther into the yard between stations
    # 8.1 and 30.7. Split rails at both plan steps and bring the entry out.
    for left, right, depth in [
        (3.44, 8.18, 22.297),
        (8.18, 30.698, 24.418),
        (30.698, 51.369, 22.297),
    ]:
        m.angles.append((-math.pi / 2, -depth, (left + right) / 2))
        for z in np.arange(3.44, 13.303, 0.268):
            m.box(0, -0.082, z, right - left, 0.122, 0.052, IRON)
        m.angles.pop()
    m.angles.append((-math.pi / 2, -22.298, 26.78))
    for u in [-17.311, -10.211]:
        glazing(m, u, 4.045, 5.924)
    m.angles.pop()
    m.angles.append((-math.pi / 2, -24.418, 25.851))
    for u in [8.932, 15.241]:
        glazing(m, u, 4.045, 4.546)
    opening(m, 0, 0.158, 3.209, 4.656, 2.674, 4, 1, SHADE, GLASS)
    m.box(-3.348, -0.13, 3.048, 1.71, 0.237, 3.547, SHADE)
    m.ring(-3.348, -0.283, 5.12, 0.004, 0.402, (38, 63, 88), 32)
    m.ring(-3.348, -0.285, 5.12, 0.374, 0.397, LIGHT, 32)
    for j in range(6):
        m.box(-3.348, -0.289, 4.978 + 0.039 * j, 0.49, 0.008, 0.009, LIGHT)
    m.box(0, -0.717, 6.021, 8.812, 1.605, 0.245, SHADE)
    m.angles.pop()
    for x in (-12.85, -8.8, -4.75):
        for y in (65.966, 70.298):
            m.lathe(
                x,
                y,
                [(1.799, 2.853), (1.799, 20.818), (0.99, 21.676), (0.02, 21.692)],
                SHEET,
                20,
            )
            for z in (4.173, 19.571):
                m.lathe(x, y, [(1.83, z), (1.83, z + 0.117)], SHADE, 20)
    m.angles.append((math.pi / 2, 60.957, 56.87))
    for u in (-45.468, -28.115, -14.13, 12.505, 30.126, 45.602):
        dock(m, u, 3.292, 4.979, 4.967)
    for u in np.linspace(-55.258, 55.258, 17):
        m.box(u, -0.135, 3.161, 0.221, 0.278, 9.352, SHEET)
    m.angles.pop()
    m.box(41.716, 118.147, 10.546, 37.55, 9.162, 0.283, OLD)
    for x in np.linspace(23.064, 60.353, 7):
        m.pole(x, 122.248, 0.134, 2.737, 10.61, IRON)
        beam(m, (x, 122.248, 10.469), (x, 113.559, 10.469), 0.169, SHADE)


def tank_yard(site, q):
    # C3374. The north end is three separate heights in the 2024 cloud.
    # Choose the surveyed local origin, not the mean of the rounded polygon.
    u, v = math.cos(ANGLE), math.sin(ANGLE)
    origin = (np.array([632.2625, 959.245]) - BASE) @ np.array([(u, v), (-v, u)]).T
    site.angles.append((0, *origin))
    main = sh.Polygon(q - origin).intersection(sh.box(-14, -15, 14, 4.157))
    prism(site, main, 1.57, 9.157, WALL, "paint", 0, 0, 0.101, TOP)
    frame(site, (-7.362, 4.157), (-7.531, -13.041))
    dock(site, -1.65, 3.204, 4.869, 4.321)
    site.box(5.123, -0.173, 2.986, 1.138, 0.181, 2.441, SHADE)
    site.angles.pop()
    # Low yard building and cylinder at the north end. All z values are ODN.
    site.box(-7.167, 10.073, 1.757, 8.16, 6.362, 5.056, WALL, "paint")
    site.box(-7.167, 10.073, 6.754, 8.353, 6.559, 0.143, SHEET)
    site.box(-7.538, 6.799, 3.04, 2.267, 0.204, 2.537, SHADE)
    x, y = 1.548, 9.397
    site.lathe(x, y, [(4.434, 1.704), (4.434, 15.943), (0.059, 15.976)], SHEET, 48)
    site.poly([(x+.062*math.cos(t),y+.062*math.sin(t),15.976) for t in np.arange(8)*math.pi/4],SHEET)
    for h in np.linspace(3.332, 15.879, 11):
        site.lathe(x, y, [(4.476, h), (4.476, h + 0.081)], IRON, 48)
    site.angles.pop()


def build(m, key):
    data = json.loads(REPORT.read_bytes())
    row = next(q for q in data["extension"] + data["buildings"] if q["id"] == key)
    u = (math.cos(ANGLE), math.sin(ANGLE))
    v = (-u[1], u[0])
    q = (np.asarray(row["outline"][0]) - BASE) @ np.stack([u, v]).T
    site = Site(*BASE, 0, ANGLE)
    spec = STUDY[key]
    if key == "way/761698729":
        tank_yard(site, q)
    elif "station" not in spec:
        hall(site, sh.Polygon(q))
    else:
        z = row["ground"]
        axis, top, slope, edge = spec["station"]
        # Rebase on this unit so both halves stay inside prism's clipping extent.
        centre = np.mean(q[:-1], axis=0)
        site.angles.append((0, *centre))
        prism(
            site,
            sh.Polygon(q - centre),
            z - 1.48,
            top,
            WALL,
            "paint",
            axis,
            0,
            slope,
            TOP,
        )
        site.angles.pop()
        w = frame(site, q[edge], q[edge + 1])
        for x in np.linspace(-w * 0.484, w * 0.484, round(w / 4.4) + 1):
            site.box(x, -0.089, z - 0.61, 0.169, 0.192, top - z - 1.162, SHEET)
        dock(site, -w * 0.118, z, min(w * 0.226, 5.758), min(4.634, top - z - 1.215))
        site.box(w * 0.218, -0.168, z - 0.126, 1.084, 0.136, 2.292, SHADE)
        site.angles.pop()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
