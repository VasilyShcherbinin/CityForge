"""Grounded street furniture at the Above Bar and Guildhall study cameras.

Use from the repository root. Dimensions in ENU metres. Placements are estimates
between existing tree pits, not surveyed as-built street inventories. Photograph
checks: studies/city-centre, Above Bar terrace (slim lamps and cycle parking)
and Cafe Parfait/White House (beacons, zebra and red tactile paving).
Additional references for street seating, planting and Sheffield stand form:
https://www.gosouthampton.co.uk/news-articles/street-art-in-southampton/
https://www.gosouthampton.co.uk/news-articles/paddington-bear-finds-a-new-home-on-guildhall-square/
https://www.southampton.gov.uk/media/qz0fwx5m/parking-standards-spd-final-adopted-version-2011_tcm63-367716.pdf#page=29
"""

import itertools
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np
import shapely as sh

GRID = Path("unreal/CityForge/Content/CityForge/SurveyCentre10/ground.bin")
DARK = (39, 44, 45)
IRON = (64, 71, 72)
STEEL = (159, 158, 150)
OAK = (163, 108, 66)
WHITE = (224, 220, 203)


def shade(c, k):
    return tuple(round(v * k) for v in c)


def tube(m, a, b, r, c, n=8):
    """Capped metal stock, including inclined and horizontal members."""
    a, b = np.asarray(a), np.asarray(b)
    w = b - a
    w = w / np.linalg.norm(w)
    u = np.cross(w, [0, 0, 1] if abs(w[2]) < 0.95 else [1, 0, 0])
    u = u / np.linalg.norm(u)
    v = np.cross(w, u)
    ring = [r * (u * cos(tau * i / n) + v * sin(tau * i / n)) for i in range(n)]
    m.poly(a + ring[::-1], c, "paint")
    m.poly(b + ring, c, "paint")
    for i, p in enumerate(ring):
        q = ring[i - 1]
        m.poly([a + q, a + p, b + p, b + q], c, "paint")


def turn(m, z, profile, c, n=16):
    rings = [
        [(r * cos(tau * i / n), r * sin(tau * i / n), z + h) for i in range(n)]
        for h, r in profile
    ]
    for a, b in itertools.pairwise(rings):
        for i in range(n):
            m.poly([a[i - 1], a[i], b[i], b[i - 1]], c, "paint")
    m.poly(rings[-1], c, "paint")


def seat(m, z, rng):
    b = m.box
    for x in (-0.705, 0.705):
        b(x, 0, z - 0.075, 0.09, 0.17, 0.45, DARK, "paint")
        b(x, 0, z + 0.354, 0.075, 0.52, 0.057, IRON, "paint")
        b(x, 0, z - 0.055, 0.18, 0.38, 0.15, IRON, "paint")
        for y in (-0.127, 0.127):
            b(x, y, z + 0.095, 0.045, 0.045, 0.02, STEEL, "paint")
        tube(m, (x, 0.192, z + 0.37), (x, 0.328, z + 0.866), 0.034, DARK)
        tube(m, (x, -0.188, z + 0.41), (x, -0.19, z + 0.63), 0.023, DARK)
        tube(m, (x, -0.197, z + 0.627), (x, 0.245, z + 0.627), 0.026, IRON)
    for i in range(6):
        b(
            0,
            -0.204 + i * 0.081,
            z + 0.411,
            1.92,
            0.073,
            0.046,
            shade(OAK, rng.uniform(0.80, 1.09)),
            "paint",
        )
    for i in range(4):
        b(
            0,
            0.176 + i * 0.024,
            z + 0.515 + i * 0.091,
            1.92,
            0.045,
            0.08,
            shade(OAK, rng.uniform(0.87, 1.1)),
            "paint",
        )


def litter(m, z, rng):
    # Fluted body with two open mouths, shadowed liner, metal trim and domed lid.
    turn(
        m,
        z,
        [
            (-0.07, 0.295),
            (0.10, 0.295),
            (0.132, 0.268),
            (0.67, 0.268),
            (0.7, 0.298),
            (0.75, 0.298),
        ],
        DARK,
        20,
    )
    for i in range(24):
        t = tau * i / 24
        m.box(
            0.27 * cos(t), 0.27 * sin(t), z + 0.122, 0.018, 0.018, 0.551, IRON, "paint"
        )
    for h in [0.089, 0.712, 0.946]:
        turn(m, z, [(h, 0.301), (h + 0.016, 0.301)], (186, 151, 78), 24)
    for x in (-0.232, 0.232):
        m.box(x, 0, z + 0.745, 0.088, 0.227, 0.20, DARK, "paint")
    m.box(0, 0, z + 0.746, 0.394, 0.055, 0.194, (18, 19, 18), "paint")
    turn(
        m,
        z,
        [
            (0.923, 0.295),
            (0.944, 0.295),
            (0.961, 0.295),
            (1.012, 0.237),
            (1.052, 0.137),
            (1.067, 0.05),
        ],
        IRON,
        24,
    )


def lamp(m, z, rng):
    turn(
        m,
        z,
        [
            (-0.09, 0.164),
            (0.18, 0.164),
            (0.217, 0.129),
            (0.76, 0.118),
            (0.89, 0.082),
            (5.8, 0.054),
            (5.92, 0.061),
        ],
        IRON,
    )
    for h in (0.20, 0.75, 5.52):
        turn(
            m,
            z,
            [(h, 0.134 if h < 1 else 0.065), (h + 0.037, 0.134 if h < 1 else 0.065)],
            DARK,
        )
    m.box(0, -0.26, z + 5.83, 0.169, 0.6, 0.083, DARK, "paint")
    m.box(0, -0.588, z + 5.835, 0.31, 0.55, 0.095, IRON, "paint")
    m.box(0, -0.596, z + 5.795, 0.266, 0.485, 0.04, WHITE, "paint")
    for y in np.linspace(-0.785, -0.402, 7):
        m.box(0, y, z + 5.789, 0.272, 0.011, 0.008, STEEL, "paint")


def beacon(m, z, rng):
    turn(
        m,
        z,
        [(-0.08, 0.093), (0.241, 0.093), (0.34, 0.052), (2.253, 0.052), (2.29, 0.091)],
        DARK,
    )
    for i in range(4):
        turn(m, z, [(0.43 + i * 0.47, 0.054), (0.664 + i * 0.47, 0.054)], WHITE)
    turn(
        m,
        z,
        [(2.445 + 0.16 * sin(t), 0.16 * cos(t)) for t in np.linspace(-1.38, 1.44, 11)],
        (253, 186, 35),
        20,
    )


def planter(m, z, rng):
    # Staved hardwood tub, recessed soil, blackened straps and galvanised bolts.
    b = m.box
    b(0, 0, z - 0.084, 1.61, 0.75, 0.20, DARK, "paint")
    b(0, 0, z + 0.106, 1.60, 0.74, 0.48, (67, 48, 37), "plain")
    for s in (-1, 1):
        for i in range(15):
            b(
                (i - 7) * 0.11,
                s * 0.39,
                z + 0.10,
                0.103,
                0.04,
                0.542,
                shade(OAK, rng.uniform(0.69, 1.035)),
                "paint",
            )
        for i in range(7):
            b(
                s * 0.822,
                (i - 3) * 0.109,
                z + 0.1,
                0.044,
                0.102,
                0.54,
                shade(OAK, rng.uniform(0.69, 1.035)),
                "paint",
            )
        for h in (0.148, 0.54):
            b(0, s * 0.418, z + h, 1.70, 0.019, 0.049, IRON, "paint")
            b(s * 0.852, 0, z + h, 0.018, 0.839, 0.049, IRON, "paint")
            for x in (-0.762, 0, 0.762):
                b(x, s * 0.431, z + h + 0.012, 0.022, 0.012, 0.022, STEEL, "paint")
        b(0, s * 0.39, z + 0.638, 1.73, 0.085, 0.032, IRON, "paint")
        b(s * 0.823, 0, z + 0.638, 0.085, 0.69, 0.032, IRON, "paint")

    def leaf(p, q, width, bend, c):
        d = q - p
        l = np.array([-d[1], d[0], 0])
        l *= width / np.linalg.norm(l)
        mid = p + 0.53 * d + [0, 0, bend]
        for centre, sign, tint in [
            (mid + [0, 0, 0.011], 1, c),
            (mid - [0, 0, 0.012], -1, shade(c, 0.78)),
        ]:
            ring = [p, mid - l, q, mid + l][::sign]
            for i in range(4):
                m.poly([ring[i - 1], ring[i], centre], tint, "plain")

    for i in range(14):
        x = (i % 7 - 3) * 0.213 + rng.uniform(-0.047, 0.047)
        y = (-0.17 if i < 7 else 0.17) + rng.uniform(-0.066, 0.066)
        p = np.array([x, y, z + 0.574])
        # Alternating fountain grasses, low trailing leaves and winter pansies.
        grass = i in (2, 4, 10)
        for j in range(20 if grass else 15):
            a = j * 2.4 + rng.uniform(-0.22, 0.22)
            r = rng.uniform(0.073, 0.293)
            h = (0.58 if grass else 0.34) - r + rng.uniform(-0.08, 0.076)
            c = (
                (133, 143, 62)
                if grass
                else [(67, 99, 51), (98, 121, 61), (44, 83, 48)][j % 3]
            )
            leaf(
                p,
                p + [r * cos(a), r * sin(a), h],
                0.016 if grass else 0.042,
                0.086,
                shade(c, rng.uniform(0.75, 1.24)),
            )
        if grass:
            continue
        petal = [(186, 57, 88), (237, 174, 53), (227, 217, 194), (140, 80, 145)][i % 4]
        for j in range(3):
            stem = p + [
                rng.uniform(-0.102, 0.102),
                rng.uniform(-0.105, 0.105),
                rng.uniform(0.271, 0.36),
            ]
            tube(m, p, stem, 0.004, (80, 101, 41), 4)
            for k in range(5):
                a = tau * k / 5
                leaf(
                    stem,
                    stem + [0.047 * cos(a), 0.047 * sin(a), 0.028],
                    0.021,
                    -0.009,
                    petal,
                )
            tube(m, stem, stem + [0, 0, 0.016], 0.013, (233, 154, 50), 5)


def bicycle(m, z, rng):
    """Sheffield hoop with a locked commuter bike on the near side."""
    frame = rng.choice([(38, 104, 113), (153, 54, 42), (50, 74, 104)])
    for d in (-1, 1):
        x = 0.42 * d
        tube(m, (x, 0.125, z - 0.076), (x, 0.125, z + 0.68), 0.027, STEEL, 10)
        tube(m, (x, 0.125, z - 0.059), (x, 0.125, z + 0.028), 0.071, IRON, 12)
        tube(m, (x, 0.125, z + 0.678), (0.365 * d, 0.125, z + 0.726), 0.027, STEEL)
    tube(m, (-0.37, 0.125, z + 0.725), (0.37, 0.125, z + 0.725), 0.027, STEEL, 10)
    # Let tyres bear into sloping paving even on the downhill side.
    z -= 0.006
    y = -0.063

    def point(x, h, d=0):
        return np.array([x, y + d, z + h])

    black = (30, 28, 27)

    def hoop(x, h, r, section, c, steps=28):
        # Rotate the tyre profile in the XZ plane with a continuous tread.
        rings = []
        for i in range(steps):
            t = tau * i / steps
            rings.append(
                [
                    point(x + cos(t) * a, h + sin(t) * a, b)
                    for a, b in [
                        (r + section * cos(s * tau / 6), section * sin(s * tau / 6))
                        for s in range(6)
                    ]
                ]
            )
        for i, b in enumerate(rings):
            a = rings[i - 1]
            for k in range(6):
                m.poly([a[k - 1], a[k], b[k], b[k - 1]], c, "paint")

    for x in (-0.54, 0.54):
        hoop(x, 0.335, 0.32, 0.022, black)
        hoop(x, 0.335, 0.287, 0.016, STEEL)
        tube(m, point(x, 0.335, -0.068), point(x, 0.335, 0.068), 0.025, IRON)
        for i in range(16):
            a = tau * i / 16
            tube(
                m,
                point(x, 0.335, (-1) ** i * 0.025),
                point(x + 0.283 * cos(a), 0.335 + 0.283 * sin(a)),
                0.003,
                STEEL,
                4,
            )
    pedal = point(-0.105, 0.308)
    saddle = point(-0.246, 0.84)
    head = point(0.332, 0.794)
    for a, b in (
        (pedal, saddle),
        (saddle, head),
        (head, pedal),
        (head, point(0.31, 0.89)),
    ):
        tube(m, a, b, 0.021, frame)
    for s in (-1, 1):
        rear = point(-0.54, 0.335, s * 0.046)
        tube(m, rear, pedal, 0.012, frame)
        tube(m, rear, saddle, 0.012, frame)
        tube(m, head, point(0.54, 0.335, s * 0.049), 0.014, frame)
        tube(
            m,
            pedal,
            point(-0.105 + s * 0.11, 0.308 + s * 0.119, 0.073 * s),
            0.012,
            STEEL,
        )
        m.box(
            -0.105 + s * 0.11,
            y + 0.107 * s,
            z + 0.29 + s * 0.119,
            0.076,
            0.105,
            0.029,
            DARK,
            "paint",
        )
        tube(
            m, point(0.31, 0.986, 0.18 * s), point(0.31, 0.986, 0.279 * s), 0.02, black
        )
    tube(m, head, point(0.31, 0.986), 0.014, STEEL)
    tube(m, point(0.31, 0.986, -0.27), point(0.31, 0.986, 0.27), 0.013, STEEL)
    tube(m, saddle, point(-0.268, 0.943), 0.014, STEEL)
    m.box(-0.274, y, z + 0.929, 0.158, 0.131, 0.055, (81, 57, 42), "paint")
    m.box(-0.174, y, z + 0.941, 0.104, 0.066, 0.039, (81, 57, 42), "paint")
    for h in (0.248, 0.38):
        tube(m, point(-0.54, 0.335, -0.066), point(-0.105, h, -0.066), 0.006, IRON, 5)
    # Rear reflector, front light and yellow D-lock around the crossbar and hoop.
    m.box(-0.286, y, z + 0.892, 0.053, 0.05, 0.032, (192, 38, 31), "paint")
    m.box(0.35, y, z + 0.934, 0.078, 0.052, 0.045, WHITE, "paint")
    for x in (-0.104, 0.01):
        tube(m, point(x, 0.674, -0.044), point(x, 0.674, 0.232), 0.011, DARK)
        tube(m, point(x, 0.674, -0.044), point(x, 0.868, -0.044), 0.011, DARK)
        tube(m, point(x, 0.674, 0.232), point(x, 0.868, 0.232), 0.011, DARK)
        tube(m, point(x, 0.868, -0.044), point(x, 0.868, 0.232), 0.013, (213, 154, 41))


def crossing(m, ground):
    # StreetInputs line/yellow and realm markings are absent at this site.
    # Long axes follow the local tangent of way/301042438. Split the white
    # paint into short strips so the markings hug the triangulated road.
    centre = np.array([-1010.718, 1502.65])
    v = np.array([-0.0938, 0.99559])
    u = v[::-1] * [1, -1]

    # Local v2 asphalt is 50 mm above ground. Keep paint 5 mm above that.
    def strip(a, b, width, lift=0.055, c=(205, 202, 188)):
        a, b = np.asarray(a), np.asarray(b)
        d = b - a
        across = d[::-1] * [1, -1] * width / (2 * np.linalg.norm(d))
        steps = int(np.ceil(np.linalg.norm(d) * 2))
        for i in range(steps):
            p = a + d * i / steps
            q = p + d / steps
            pts = []
            for x, y in (p - across, p + across, q + across, q - across):
                xy = centre + x * u + y * v
                pts.append((*xy, ground(*xy) + lift))
            m.poly(pts, c, "roadpaint")

    for i in range(-3, 4):
        strip((i * 0.982, -1.40), (i * 0.982, 1.4), 0.508)
    for s in (-1, 1):
        # Buff-red blister blocks at the landing, broken give-way lines
        # across the approach lane and short zig-zags outside the crossing.
        for i in range(-3, 4):
            for j in range(2):
                a = s * (3.746 + 0.4 * j)
                strip(
                    (a, 0.4 * i - 0.195),
                    (a, 0.4 * i + 0.195),
                    0.39,
                    0.053,
                    (171, 100, 79),
                )
        for i in range(5):
            x = (i * 0.668 + 0.335) * s
            strip((x - 0.246, 2.52 * s), (x + 0.246, 2.52 * s), 0.17)
        for i in range(7):
            x = 2.84 if i % 2 else 3.18
            strip(
                (s * x, s * (2.91 + i * 2)), (s * (6.02 - x), s * (4.89 + i * 2)), 0.098
            )
            if i < 4:
                strip(
                    (s * 0.114 * (-1) ** i, s * (2.91 + i * 2)),
                    (-s * 0.114 * (-1) ** i, s * (4.89 + i * 2)),
                    0.092,
                )


# Nominal obstacle rectangles (the lamp head overhang is above clearance).
BOUNDS = {
    seat: (1.92, 0.72),
    litter: (0.61, 0.61),
    planter: (1.74, 0.87),
    bicycle: (1.77, 0.70),
    lamp: (0.33, 0.33),
    beacon: (0.20, 0.20),
}


def sites():
    # Positive x runs north up Above Bar, seat faces local -Y.
    for side, y, prop in [
        (-1, 1126.35, planter),
        (-1, 1129.0, seat),
        (1, 1129.6, bicycle),
        (1, 1133.4, litter),
        (-1, 1138.6, lamp),
        (-1, 1146.2, bicycle),
        (1, 1144.7, planter),
        (1, 1151.0, seat),
        (1, 1153.5, planter),
        (1, 1156.2, bicycle),
        (1, 1159.4, litter),
        (-1, 1165.6, litter),
        (1, 1169.1, lamp),
        (-1, 1174.0, planter),
        (-1, 1176.6, seat),
        (-1, 1179.2, bicycle),
        (-1, 1182.7, litter),
        (-1, 1193.5, lamp),
    ]:
        x = -985.321 - 0.0796 * (y - 1118.50)
        yield prop, x + 5.19 * side, y, 94.55 if side < 0 else -85.45
    for side in (-1, 1):
        # Keep the central sightline to the portico and the events floor open.
        for x, prop in [
            (-1029, planter),
            (-1032, seat),
            (-1035, planter),
            (-1044, lamp),
            (-1039 if side > 0 else -1050, litter),
        ]:
            yield (
                prop,
                x + side,
                1381.07 + side * (7.06 if prop in (planter, seat) else 8.4),
                0 if side > 0 else 180,
            )
        yield beacon, -1010.718 + side * 4.552, 1502.65 - side * 1.198, 0
    yield lamp, -1006.58, 1509.8, -84.6
    yield litter, -1005.2, 1496.1, -84.6
    yield bicycle, -1004.93, 1493.3, -84.6


def build(m):
    """Append geometry to union_castle.Geometry and return grid-safe polygons."""
    data = GRID.read_bytes()
    count = 4120 * 6880
    cells = np.frombuffer(data, dtype="u1", count=count).reshape(4120, 6880)
    heights = np.frombuffer(data, dtype="<f4", offset=count).reshape(259, 431)

    def ground(x, y):
        # Same NW-SE facet split as cityforge.ocean.terrain.Terrain.
        u, v = (2240 + x) / 8, (1600 - y) / 8
        i, j = int(u), int(v)
        u, v = u - i, v - j
        return float(
            (1 - max(u, v)) * heights[j, i]
            + min(u, v) * heights[j + 1, i + 1]
            + max(u - v, 0) * heights[j, i + 1]
            + max(v - u, 0) * heights[j + 1, i]
        )

    rng = np.random.default_rng(20261230)
    occupied = []
    for prop, x, y, angle in sites():
        a = radians(angle)
        w, d = BOUNDS[prop]
        u = np.array([cos(a), sin(a)]) * w / 2
        v = np.array([-sin(a), cos(a)]) * d / 2
        p = np.array([x, y])
        shape = sh.Polygon([p - u - v, p + u - v, p + u + v, p - u + v])
        margin = shape.buffer(0.41)
        east = np.arange(np.floor(x) - 2, np.ceil(x) + 2, 0.5) + 0.25
        north = np.arange(np.floor(y) - 2, np.ceil(y) + 2, 0.5) + 0.25
        nearby = cells[
            np.ix_(((1600 - north) * 2).astype(int), ((east + 2240) * 2).astype(int))
        ]
        if nearby[sh.intersects_xy(margin, east, north[:, None])].any() or any(
            shape.distance(prev) < 0.54 for prev in occupied
        ):
            raise ValueError(f"Obstructed {prop.__name__} at {(x, y)}")
        occupied.append(shape.buffer(max(0.06, 0.38 - min(w, d) / 2), quad_segs=4))
        m.angles.append((a, x, y))
        try:
            prop(m, ground(x, y) + 0.032, rng)
        finally:
            m.angles.pop()
    crossing(m, ground)
    return occupied
