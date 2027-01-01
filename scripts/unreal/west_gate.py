"""Western Esplanade and Westgate Street. Sources in studies/old-west/gate.json."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from old_holyrood import beam
from old_landmarks import strip, tube
from port_harbour import opening
from special_sites import Site

PIG = "way/184120222"
NORTH = (
    "way/184120211",
    "way/184120218",
    "way/184120215",
    "way/184120209",
    "way/184120207",
)
SOUTH = ("way/184121103", "way/184121093", "way/184121095", "way/184121098")
EAST = "way/184120210"
# Each index identifies the start of the street facade in v2 survey order.
FACES = {
    PIG: 8,
    EAST: 4,
    **dict(zip(NORTH, [2, 1, 1, 0, 0])),
    **dict(zip(SOUTH, [8, 6, 6, 7])),
}
KEYS = REPLACE = set(FACES)

WHITE = (227, 225, 213)
CREAM = (220, 211, 184)
SLATE = (78, 75, 71)
LEAD = (78, 77, 73)
IRON = (36, 37, 37)
OAK = (108, 80, 55)
GOLD = (178, 142, 62)
BLUE = (47, 64, 74)
RED = (139, 73, 53)
BROWN = (128, 86, 63)
STONE = (158, 149, 127)


@lru_cache(maxsize=1)
def survey():
    r = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {row["id"]: row for row in r["extension"] if row["id"] in KEYS}


def frame(key):
    r = survey()[key]
    points = np.array(r["outline"][0])
    i = FACES[key]
    x, y = points[i]
    a = math.atan2(*(points[i + 1] - points[i])[::-1])
    c, s = math.cos(a), math.sin(a)
    local = (points - [x, y]) @ np.array([[c, -s], [s, c]])
    return Site(x, y, r["ground"], a), sh.Polygon(local), local[i + 1, 0]


def prism(m, shape, z, top, c, role="paint", axis=0, ridge=None, rise=0, roof=SLATE):
    """Extrude to slabs or pitched roof halves on the exact surveyed plan."""
    parts = [shape]
    if ridge is not None:
        parts = [
            shape.intersection(
                sh.box(-100, -100, ridge if not axis else 100, ridge if axis else 100)
            ),
            shape.intersection(
                sh.box(ridge if not axis else -100, ridge if axis else -100, 100, 100)
            ),
        ]

    def h(p):
        return top if ridge is None else top - abs(p[axis] - ridge) * rise

    for geometry in parts:
        for face in sh.get_parts(geometry):
            if face.area < 0.001:
                continue
            face = sh.orient_polygons(face)
            for a, b in pairwise(face.exterior.coords):
                if a[axis] == b[axis] == ridge:
                    continue
                m.poly([(*a, z), (*b, z), (*b, h(b)), (*a, h(a))], c, role)
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(face)):
                pts = sh.orient_polygons(tri).exterior.coords[:-1]
                if roof:
                    m.poly(
                        [(*a, h(a)) for a in pts],
                        roof,
                        "tile" if ridge is not None else "paint",
                    )


def terrace_wall(m, a, b):
    x = (a + b) / 2
    m.box(x, -1.599, -0.86, b - a, 0.336, 1.191, STONE, "stone")
    m.box(x, -1.599, 0.329, b - a + 0.061, 0.377, 0.097, (189, 181, 160), "ashlar")
    for q in np.linspace(a + 0.092, b - 0.092, 1 + math.ceil((b - a) / 1.661)):
        tube(
            m,
            q,
            -1.59,
            [(0.412, 0.036), (0.76, 0.036), (0.79, 0.063), (0.87, 0.027)],
            IRON,
            8,
        )
    m.box(x, -1.593, 0.729, b - a, 0.036, 0.042, IRON)


def blockers():
    m, _, _ = frame(PIG)
    a, x, y = m.angles[-1]
    c, s = math.cos(a), math.sin(a)
    return [
        (round(x + u * c + 1.599 * s, 3), round(y + u * s - 1.599 * c, 3), 0.256)
        for first, last in ((0.28, 8.53), (11.67, 14.95))
        for u in np.linspace(first, last, 1 + math.ceil((last - first) / 0.391))
    ]


def lantern(m, x):
    m.box(x, -0.169, 1.691, 0.097, 0.321, 0.064, IRON)
    tube(m, x, -0.35, [(1.513, 0.092), (1.781, 0.158)], (227, 209, 155), 6, "lamp")
    tube(
        m,
        x,
        -0.35,
        [(1.774, 0.213), (1.843, 0.172), (1.953, 0.032), (1.988, 0.053)],
        IRON,
        6,
    )
    for a in np.linspace(0, math.tau, 6, endpoint=False):
        c, s = math.cos(a), math.sin(a)
        beam(
            m,
            (x + c * 0.098, -0.35 + s * 0.098, 1.483),
            (x + c * 0.164, -0.35 + s * 0.164, 1.783),
            0.012,
            IRON,
            4,
        )
    tube(m, x, -0.35, [(1.475, 0.118), (1.512, 0.108)], IRON, 6)


def pub_sign(m):
    # Double sided hanging board and the gold boar silhouette on the iron arm.
    x = 13.881
    m.box(x, -0.826, 7.988, 0.061, 1.773, 0.071, IRON)
    m.box(x, -0.077, 7.617, 0.188, 0.169, 0.521, IRON)
    for d in (0.708, 1.451):
        m.box(x, -d, 7.539, 0.027, 0.026, 0.441, IRON)
    m.box(x, -1.085, 6.52, 0.124, 1.144, 1.102, IRON)
    for s in (-1, 1):
        m.angles.append((s * math.pi / 2, x + s * 0.063, -1.085))
        for z in (6.599, 7.536):
            m.box(0, -0.007, z, 1.027, 0.016, 0.019, GOLD)
        for side in (-1, 1):
            m.box(0.514 * side, -0.007, 6.607, 0.017, 0.016, 0.938, GOLD)
        for a, b in pairwise(np.linspace(0, math.tau, 21)):
            m.poly(
                [
                    (0, -0.022, 7.027),
                    (0.287 * math.cos(a), -0.022, 7.027 + 0.147 * math.sin(a)),
                    (0.287 * math.cos(b), -0.022, 7.027 + 0.147 * math.sin(b)),
                ],
                GOLD,
            )
        for q in (-0.187, 0.136):
            m.box(q, -0.018, 6.816, 0.047, 0.017, 0.123, GOLD)
        m.box(-0.288, -0.015, 6.974, 0.151, 0.022, 0.132, GOLD)
        m.poly(
            [(-0.321, -0.027, 7.089), (-0.231, -0.027, 7.096), (-0.321, -0.027, 7.211)],
            GOLD,
        )
        m.angles.pop()


def portico(m):
    # Fourth axis, stepped porch with glazed door, transom and narrow sidelights.
    m.angles.append((0, 10.116, 0))
    for i in range(4):
        m.box(
            0,
            -1.023,
            -0.68,
            2.924,
            2.138 - i * 0.432,
            0.36 + 0.137 * i,
            STONE,
            "ashlar",
        )
    m.box(0, 0.081, 0.133, 2.319, 0.13, 2.572, IRON)
    for sign in (-1, 1):
        x = sign * 1.147
        tube(
            m,
            x,
            -0.559,
            [
                (0.131, 0.212),
                (0.227, 0.212),
                (0.315, 0.162),
                (0.39, 0.141),
                (2.36, 0.116),
                (2.468, 0.161),
                (2.551, 0.165),
            ],
            WHITE,
            12,
        )
        m.box(x, -0.565, 2.518, 0.371, 0.411, 0.108, WHITE)
        lantern(m, 1.795 * sign)
        opening(m, 0.73 * sign, 0.063, 0.691, 0.43, 1.806, 1, 3)
    m.box(0, -0.064, 0.174, 0.904, 0.147, 2.313, WHITE)
    opening(m, 0, 0.124, 0.937, 0.733, 1.348, 2, 3)
    m.box(-0.332, -0.234, 1.018, 0.031, 0.073, 0.283, IRON)
    m.box(0, -0.332, 2.605, 2.768, 1.086, 0.253, WHITE)
    m.box(0, -0.347, 2.843, 2.946, 1.176, 0.089, IRON)
    m.angles.pop()
    pub_sign(m)


def pig(m, shape, w):
    # The three-storey Esplanade facade has a shallow parapet and battlements.
    # Form real recessed openings rather than drawing frames onto the render.
    main = shape.intersection(sh.box(-1, 0.403, 20, 9.22))
    prism(m, main, -1.09, 10.337, WHITE, axis=1, ridge=2.872, rise=0.322)
    m.box(w / 2, 0.236, -1.094, w, 0.484, 1.687, WHITE)
    axes = (1.928, 4.394, 7.529, 10.116, 12.557)
    for row, (base, top, lintel) in enumerate(
        ((0.591, 2.574, 3.582), (3.58, 5.774, 6.884), (6.882, 8.566, 9.594))
    ):
        previous = 0
        for i, x in enumerate(axes):
            entry = row == 0 and i == 3
            half = 1.069 if entry else 0.554
            stop = x - half
            m.box(
                (previous + stop) / 2,
                0.239,
                base,
                stop - previous,
                0.478,
                top - base,
                WHITE,
            )
            previous = x + half
            if not entry:
                opening(
                    m,
                    x,
                    -0.224,
                    base + 0.043,
                    0.957,
                    top - base - 0.139,
                    3,
                    4,
                    WHITE,
                    (49, 61, 62),
                )
                m.box(x, -0.069, base - 0.064, 1.278, 0.302, 0.089, IRON)
        m.box((previous + w) / 2, 0.241, base, w - previous, 0.482, top - base, WHITE)
        m.box(w / 2, 0.23, top, w, 0.46, lintel - top, WHITE)
    # Drop the threshold to the porch by facing the foundation in the doorway.
    m.box(10.116, -0.064, 0.126, 2.161, 0.137, 0.552, IRON)
    for i in range(14):
        x = (i + 0.5) * w / 14
        m.box(x, 0.149, 9.587, 0.829, 0.344, 0.327, WHITE)
        m.box(x, 0.151, 9.914, 0.864, 0.393, 0.036, (211, 205, 191))
    for x in (0.271, w - 0.243):
        tube(
            m,
            x,
            -0.066,
            [(-0.58, 0.039), (9.019, 0.039), (9.213, 0.115), (9.298, 0.115)],
            IRON,
            8,
        )
    for a, b in ((0.277, 8.516), (11.676, w - 0.309)):
        terrace_wall(m, a, b)
        m.box((a + b) / 2, -0.68, -0.636, b - a, 1.564, 0.653, STONE, "ashlar")
    for x in (8.494, 11.691):
        m.box(x, -1.566, -0.553, 0.41, 0.383, 1.906, STONE, "stone")
        m.box(x, -1.569, 1.347, 0.478, 0.445, 0.076, STONE, "ashlar")
    for x in (2.176, 5.378, 13.473):
        tube(
            m,
            x,
            -0.741,
            [(0.02, 0.209), (0.079, 0.194), (0.109, 0.041), (0.681, 0.041)],
            IRON,
            7,
        )
        tube(m, x, -0.741, [(0.683, 0.395), (0.731, 0.395)], OAK, 18)
    portico(m)
    # Red brick historic houses backing Westgate Street, with a timber and
    # glass infill to the inner yard identified in PWP's rear photographs.
    middle = shape.intersection(sh.box(-1, 9.22, 20, 15.638))
    end = shape.intersection(sh.box(-1, 15.638, 20, 25))
    prism(m, middle, -1.158, 8.414, RED, "brick", axis=0, ridge=13.22, rise=0.288)
    prism(m, end, -1.157, 7.153, RED, "brick", axis=1, ridge=19.572, rise=0.452)
    # Follow edge 1 to 2 so negative local Y and the glazing face the lane.
    m.angles.append((math.atan2(14.336, 0.606), 15.819, 8.87))
    for q in (11.353, 9.010, 6.517, 3.496, 1.982):
        for h in (1.381, 4.163):
            opening(m, q, 0.024, h, 0.965, 1.571, 3, 4, WHITE)
            m.box(q, -0.108, h + 1.662, 1.198, 0.115, 0.102, BROWN, "brick")
    m.box(13.285, -0.044, 0.453, 1.297, 0.191, 2.271, BROWN, "brick")
    m.box(13.285, -0.148, 0.595, 0.991, 0.07, 2.043, IRON)
    m.box(0.703, -0.034, 0.516, 1.773, 0.108, 2.154, WHITE)
    m.box(3.503, -0.061, 5.958, 7.1, 0.343, 0.831, RED, "brick")
    m.box(3.503, -0.057, 6.759, 7.144, 0.409, 0.092, STONE, "ashlar")
    m.angles.pop()
    m.angles.append((-math.pi / 2, 4.251, 12.367))
    m.box(0, 0.006, 2.473, 5.781, 0.55, 3.142, (172, 134, 95), "paint")
    for h in np.arange(2.55, 5.577, 0.182):
        m.box(0, -0.287, h, 5.779, 0.026, 0.019, (117, 87, 58))
    opening(m, 1.13, 0.302, 3.762, 2.218, 0.917, 1, 1, IRON)
    for h in (0.443, 2.186, 3.929):
        opening(m, -1.567, 0.303, h, 1.76, 1.721, 1, 1, IRON)
    m.angles.pop()
    for x, y, z in [
        (1.44, 3.756, 10.061),
        (14.52, 3.322, 10.45),
        (13.87, 12.656, 8.961),
        (8.72, 19.48, 7.994),
    ]:
        m.box(x, y, z - 2.626, 0.818, 0.495, 2.689, RED, "brick")
        m.box(x, y, z, 0.867, 0.566, 0.157, BROWN, "brick")
        for dx in (-0.189, 0.189):
            tube(
                m,
                x + dx,
                y,
                [
                    (z + 0.139, 0.121),
                    (z + 0.531, 0.082),
                    (z + 0.534, 0.106),
                    (z + 0.621, 0.106),
                ],
                RED,
                8,
            )


def projecting(m, x, z, w, h, frame, shallow=False):
    """Angled return of an oriel window, with a faceted cap and deep sill."""
    out = 0.62 if shallow else 0.843
    m.box(x, -out / 2, z, w, out, h, frame, "paint")
    for a, b in ((z - 0.112, 0.108), (z + h, 0.184)):
        m.box(
            x,
            -out / 2,
            a,
            w + 0.184,
            out + 0.128,
            b,
            WHITE if a < z else SLATE,
            "paint",
        )
    opening(m, x, out + 0.038, z + 0.089, w - 0.193, h - 0.187, 2, 2, frame)
    for sign in (-1, 1):
        m.angles.append((sign * math.pi / 2, x + sign * w / 2, -out / 2))
        opening(m, 0, 0.049, z + 0.114, out - 0.204, h - 0.226, 1, 2, frame)
        m.angles.pop()


def door(m, x, z, depth=0.16, c=BLUE):
    m.box(x, -depth, z - 0.068, 1.372, 0.178, 2.346, IRON)
    m.box(x, -depth - 0.104, z, 1.07, 0.067, 2.158, c)
    m.box(x - 0.403, -depth - 0.158, z + 1.111, 0.062, 0.077, 0.209, STONE)
    m.box(x, -depth - 0.139, z + 0.814, 0.349, 0.029, 0.067, STONE)
    m.box(x, -depth - 0.076, z - 0.206, 1.418, 0.597, 0.206, BROWN, "brick")


def rear(m, shape, top):
    # Attach rear lights directly to the longest outward-facing garden edge.
    edges = [
        (np.array(a), np.array(b))
        for a, b in pairwise(shape.exterior.coords)
        if b[0] < a[0] - 0.5
    ]
    a, b = max(edges, key=lambda p: np.linalg.norm(p[1] - p[0]))
    span = np.linalg.norm(b - a)
    m.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
    for h in np.arange(1.089, top - 1.429, 2.673):
        opening(m, 0, 0.056, h, min(2.387, span - 0.46), 1.287, 2, 1)
    m.angles.pop()


def north(m, key, shape, w):
    i = NORTH.index(key)
    c = CREAM if i == 4 else WHITE
    joinery = (194, 150, 42) if i == 3 else WHITE
    ground = 2.813
    prism(
        m,
        shape,
        -0.89,
        ground,
        CREAM if i == 4 else RED,
        "brick" if i != 4 else "paint",
        roof=None,
    )
    prism(m, shape, ground, 9.852, c, axis=1, ridge=2.941, rise=0.354)
    # Broad floor-to-ceiling first-floor oriels. The fourth house still had
    # yellow joinery in Webster's photograph, the east return is cream.
    x = 1.956 if i != 1 else 3.248
    entrance = w - 0.793 if i != 1 else 0.804
    if i == 4:
        entrance = w - 1.121
        x = 1.828
        m.box(entrance, -0.063, -0.082, 1.981, 0.148, 2.883, (87, 75, 61))
        for s in range(3):
            m.box(
                entrance,
                -0.193,
                -0.122 + s * 0.14,
                1.855,
                0.634 - 0.171 * s,
                0.136,
                RED,
                "brick",
            )
        beam(
            m,
            (entrance - 0.842, -0.361, 0.708),
            (entrance - 0.231, -0.189, 1.137),
            0.029,
            LEAD,
        )
        m.box(entrance, -0.063, 7.112, 0.99, 0.153, 1.729, SLATE)
    else:
        door(m, entrance, 0.032, 0.019, (58, 44, 36))
    opening(m, x, 0.039, 1.098, 1.123, 1.155, 1, 1, joinery)
    projecting(m, x, 2.867, 2.943, 2.213, joinery)
    if i != 4:
        for sign in (-1, 1):
            opening(m, x + sign * 0.817, 0.048, 6.143, 1.022, 1.463, 1, 2, joinery)
        m.box(x, -0.071, 7.791, 3.611, 0.169, 0.842, (69, 61, 56))
        for q in np.linspace(-1.727, 1.727, 26):
            m.box(x + q, -0.154, 7.804, 0.023, 0.042, 0.826, (44, 40, 36))
    else:
        opening(m, x, 0.076, 6.437, 1.217, 1.421, 1, 2)
    m.box(w / 2, -0.01, 8.803, w + 0.072, 0.239, 0.19, c)
    # Preserve the stepped top storeys visible along the street.
    m.box(w / 2, 0.36, 7.511, w, 0.748, 1.468, c)
    if i < 4:
        m.box(x, -0.702, 5.113, 3.158, 0.466, 0.326, (56, 51, 48))
    tube(m, 0.06, -0.07, [(-0.359, 0.04), (8.764, 0.04)], LEAD, 7)
    if i in (0, 4):
        sign = -1 if i == 0 else 1
        m.angles.append((sign * math.pi / 2, 0 if i == 0 else w, 3.215))
        for v in (-1.29, 1.29):
            for h in (1.648, 4.233, 7.161):
                opening(m, v, 0.069, h, 1.212, 0.579 if h < 2 else 0.991, 1, 1)
        m.angles.pop()
    # Small rear projections are surveyed separately at each dwelling.
    rear(m, shape, 8.62)


def east(m, shape, w):
    # The taller gable sits on the Bugle Street side. The west bay drops a
    # storey, tracking the true roof break in the survey rather than a full box.
    west = sh.intersection(shape, sh.box(-1, -1, 5.493, 10))
    east = sh.intersection(shape, sh.box(5.493, -1, 15, 10))
    prism(m, west, -1.1, 5.775, CREAM, axis=1, ridge=2.119, rise=0.333)
    prism(m, east, -1.1, 10.022, CREAM, axis=0, ridge=7.667, rise=0.62)
    door(m, 4.319, -0.204, 0.127, IRON)
    projecting(m, 1.999, 2.194, 2.641, 2.243, WHITE)
    for x in (6.631, 8.783):
        opening(m, x, 0.051, 3.433, 0.981, 1.72, 1, 2)
        opening(m, x, 0.051, 6.498, 0.981, 1.456, 1, 2)
    door(m, 9.897, 0.133, 0.124, (74, 70, 62))
    m.box(7.968, -0.069, 2.027, 2.331, 0.176, 0.284, IRON)
    opening(m, 6.695, 0.137, 0.546, 1.472, 1.298, 2, 1)
    m.angles.append((math.pi / 2, w, 3.288))
    for h in [1.127, 3.945, 6.798]:
        opening(m, 0, 0.061, h, 1.728, 1.32, 2, 1)
    m.angles.pop()
    rear(m, shape, 7.841)


def south(m, key, shape, w):
    i = SOUTH.index(key)
    if i == 1:
        # Recessed garage doors and through passage beneath the cream bridge.
        prism(m, shape, 2.833, 6.571, WHITE, axis=1, ridge=2.262, rise=0.472)
        m.box(w / 2, 2.26, 2.729, w, 4.526, 0.153, SLATE)
        m.box(0.209, 2.235, -0.936, 0.435, 4.461, 3.69, BROWN, "brick")
        m.box(w - 0.296, 2.23, -0.901, 0.601, 4.46, 3.68, BROWN, "brick")
        m.box(3.662, 3.119, -0.918, 6.515, 2.643, 3.717, BROWN, "brick")
        for j in range(3):
            x = 1.493 + 2.08 * j
            m.box(x, 1.729, 0.249, 1.978, 0.157, 2.078, CREAM)
            for k in range(10):
                m.box(x, 1.632, 0.396 + 0.184 * k, 1.924, 0.044, 0.025, STONE)
        opening(m, 6.69, 0.104, 3.761, 1.537, 1.137, 2, 1, IRON)
        m.box(4.192, -0.057, 3.56, 1.433, 0.124, 0.481, (62, 75, 68))
        m.box(4.192, -0.134, 3.814, 1.107, 0.04, 0.032, CREAM)
    elif i == 3:
        prism(m, shape, -1, 7.643, CREAM, axis=1, ridge=3.021, rise=0.456)
        for x in (1.192, 3.085, 4.891):
            opening(m, x, 0.069, 1.122, 1.157, 1.421, 1, 1, IRON)
            opening(m, x, 0.069, 5.093, 1.131, 0.644, 1, 1, IRON)
        door(m, w - 0.856, 0.028, 0.09, IRON)
        m.box(w - 0.856, -0.176, 2.249, 1.526, 0.751, 0.103, IRON)
        tube(m, 0.219, -0.117, [(-0.322, 0.046), (6.152, 0.046)], IRON)
    else:
        prism(
            m,
            shape,
            -0.938,
            7.939 if i == 2 else 7.462,
            BROWN,
            "brick",
            axis=0 if i == 2 else 1,
            ridge=w / 2 if i == 2 else 3.213,
            rise=0.442,
        )
        projecting(m, w * 0.532, 3.021, 1.567, 1.568, IRON, True)
        opening(m, w * 0.532, 0.083, 0.931, 1.114, 0.991, 1, 1, IRON)
        if i == 2:
            opening(m, w * 0.532, 0.038, 5.924, 1.066, 0.941, 1, 1, IRON)
            for x in (0, w):
                strip(m, (x, 6.583), (w / 2, 7.939), 0.093, 0.131, SLATE)
            # Recessed link connecting the neighbouring brick gables.
            m.box(1.009, -0.033, -0.697, 1.638, 0.129, 3.163, (64, 50, 42))
            m.box(1.008, -0.257, 2.451, 1.783, 0.511, 2.387, WHITE)
            opening(m, 1.019, 0.563, 3.368, 1.076, 0.912, 1, 1, IRON)
        else:
            projecting(m, 1.128, 3.041, 1.217, 2.161, IRON, True)
            opening(m, 1.128, 0.074, 1.241, 0.987, 0.819, 1, 1, IRON)
    for x in (0.186, w - 0.138):
        tube(m, x, -0.093, [(-0.658, 0.048), (5.482, 0.048)], IRON, 7)
    rear(m, shape, 6.416)


def build(m, key):
    site, shape, width = frame(key)
    if key == PIG:
        pig(site, shape, width)
    elif key in NORTH:
        north(site, key, shape, width)
    elif key == EAST:
        east(site, shape, width)
    else:
        south(site, key, shape, width)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
