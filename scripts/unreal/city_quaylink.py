"""Town Quay cross-ridge and four-bay brick elevation. Survey coordinates are ODN."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/quaylink.json").read_bytes())
KEYS = set(REGISTER)
REPLACE = {k for k, r in REGISTER.items() if r["unit"] != "1281"}
STOCK = (147, 106, 77)
SAND = (170, 130, 95)
TEAK = (84, 52, 44)
BROWN = (60, 46, 40)
PITCH = (72, 65, 59)
GLASS = (103, 125, 132)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (158, 81, 61)
BUFF = (190, 147, 109)
WARM = (224, 204, 170)
FACING = (228, 216, 192)
CHAR = (51, 48, 47)
TURQUOISE = (43, 99, 93)
NIGHT = (57, 68, 72)


class QuayLink(Row):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        a, b = self.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        self.outline = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T

    def face(self, i):
        a, b = self.outline[i : i + 2]
        dx, dy = b - a
        self.angles.append((math.atan2(dy, dx), *a))
        return math.hypot(dx, dy)

    def hood(self, x, z, w, rise, depth, segments, stone, alternate=False):
        def point(t, o):
            return (x + t * (w / 2 + o * 0.38), -depth, z + rise * (1 - t * t) + o)

        for i, (a, b) in enumerate(pairwise(np.linspace(-1, 1, segments + 1))):
            col = CLAY if alternate and i % 2 else stone
            self.poly(
                [
                    point(a, 0),
                    point(b, 0),
                    point(b, 0.378 if alternate else 0.146),
                    point(a, 0.378 if alternate else 0.146),
                ],
                col,
                "brick" if col == CLAY else "ashlar",
            )
            self.poly(
                [
                    (x + a * w * 0.5, -depth + 0.014, z - 0.01),
                    (x + b * w * 0.5, -depth + 0.014, z - 0.01),
                    point(b, 0),
                    point(a, 0),
                ],
                (65, 79, 80),
                "glass",
            )

    def sash(self, x, z, w, h):
        self.panel(x, 0.33, z, w, h, WHITE)
        col = self.rng.uniform(0.91, 1.106) * np.array((110, 120, 123))
        self.panel(x, 0.347, z + 0.062, w - 0.14, h - 0.134, col, "glass")
        for j in range(7):
            self.panel(
                x - w * 0.428 + (j + 0.5) * 0.849 * w / 7,
                0.36,
                z + 0.085,
                0.021,
                h - 0.177,
                np.array(col) * 1.083,
            )

    def terrace(self):
        col = (139, 73, 56)
        stone = (192, 185, 172)
        self.box(self.w * 0.5, -0.091, -0.47, self.w, 0.291, 10.093, col, "brick")
        for z, h, d, c in [
            (-0.69, 1.278, 0.346, stone),
            (3.871, 0.125, 0.492, PALE),
            (4.03, 0.158, 0.451, stone),
            (4.208, 0.103, 0.498, SLATE),
            (8.993, 0.238, 0.48, PALE),
            (9.322, 0.18, 0.497, BROWN),
            (9.58, 0.168, 0.485, SLATE),
        ]:
            self.box(self.w * 0.5, -d * 0.5, z, self.w + 0.044, d, h, c, "ashlar")
        for i in range(5):
            x = 0.382 + i * 2.51
            for z in np.arange(0.646, 3.105, 0.246):
                self.box(x, -0.242, z, 0.537, 0.284, 0.211, col, "brick")
            self.box(x, -0.28, 3.091, 0.609, 0.357, 0.129, stone, "ashlar")
            for j in range(-2, 3):
                self.box(
                    x + j * 0.12, -0.427, 2.959, 0.073, 0.141, 0.186, stone, "ashlar"
                )
            self.box(x, -0.258, 3.186, 0.469, 0.355, 0.734, stone, "ashlar")
            self.lathe(
                x, -0.468, [(0.061, 3.59), (0.081, 3.654), (0.032, 3.744)], PITCH, 8
            )
        for j in range(4):
            x = self.w / 2 + 2.51 * (j - 1.5)
            self.panel(x, 0.273, 4.811, 1.714, 2.846, stone)
            self.sash(x, 4.984, 1.322, 2.622)
            self.panel(x, 0.401, 6.245, 1.328, 0.072, WHITE)
            self.box(x, -0.311, 4.761, 1.837, 0.302, 0.163, PALE, "ashlar")
            self.poly(
                [
                    (x - 0.999, -0.318, 7.434),
                    (x + 0.999, -0.318, 7.434),
                    (x, -0.318, 8.474),
                ],
                stone,
                "ashlar",
            )
            self.hood(x, 7.599, 1.329, 0.207, 0.411, 12, stone)
            for s in (-1, 1):
                a = x + s * 1.062
                self.poly(
                    [
                        (a, -0.335, 7.652),
                        (x, -0.335, 8.322),
                        (x, -0.335, 8.562),
                        (a, -0.335, 7.891),
                    ][::s],
                    stone,
                    "ashlar",
                )
                self.beam(a, x, 7.885, 8.549, 0.169, 0.39)
                self.box(
                    x + 0.816 * s, -0.321, 7.157, 0.231, 0.178, 0.721, stone, "ashlar"
                )
            self.panel(x, 0.319, 3.2, 2.205, 0.72, stone)
            self.hood(x, 3.141, 1.836, 0.203, 0.411, 9, stone, True)
            if j < 3:
                self.sash(x, 1.032, 1.63, 2.114)
                self.panel(x, 0.41, 2.064, 1.604, 0.061, WHITE)
                self.box(x, -0.288, 0.831, 1.937, 0.299, 0.212, stone, "ashlar")
                self.panel(x, 0.362, 0.131, 0.39, 0.162, INK)
                for u in range(6):
                    self.panel(x - 0.157 + 0.061 * u, 0.376, 0.132, 0.014, 0.157, SLATE)
            else:
                self.panel(x, 0.324, 0.022, 1.795, 3.135, stone)
                self.panel(x, 0.351, 0.047, 1.423, 2.971, (54, 44, 43))
                self.panel(x, 0.372, 2.565, 1.409, 0.104, PALE)
                self.hood(x, 2.169, 1.47, 0.282, 0.422, 10, stone)
                for u in (-0.321, 0.321):
                    for z in (0.181, 1.216):
                        self.panel(x + u, 0.382, z, 0.546, 0.926, (68, 46, 38))
                self.panel(x - 0.272, 0.417, 1.101, 0.347, 0.057, BUFF)
                self.box(x, -0.572, -0.171, 1.643, 0.48, 0.25, stone, "stone")
                self.panel(x - 1.174, 0.405, 1.423, 0.41, 0.317, INK)
                self.panel(x - 1.174, 0.423, 1.533, 0.32, 0.061, BUFF)
            self.box(x, 1.77, 9.357, 1.634, 2.117, 1.521, NIGHT, "paint")
            self.light(x, 9.687, 1.153, 0.961, -0.655, PALE, 3)
            self.box(x, 1.76, 10.853, 1.821, 2.278, 0.157, INK, "paint")
        for x in (0.189, self.w - 0.189):
            self.box(x, -0.327, 3.183, 0.353, 0.431, 1.424, stone, "ashlar")
            self.lathe(
                x,
                -0.337,
                [(0.151, 4.49), (0.197, 4.612), (0.168, 4.738), (0.011, 4.882)],
                stone,
                10,
            )
        for x in np.linspace(0.217, self.w - 0.217, 37):
            self.box(x, -0.283, 8.782, 0.143, 0.337, 0.263, stone, "ashlar")
        self.box(self.w * 0.52, 4.031, 11.132, 1.116, 0.677, 1.634, col, "brick")
        self.box(self.w * 0.52, 4.031, 12.762, 1.309, 0.817, 0.127, stone, "ashlar")
        for x in (0.501, 4.515, 9.497):
            self.lathe(
                x,
                -1.72,
                [
                    (0.071, -0.381),
                    (0.068, 0.744),
                    (0.104, 0.814),
                    (0.061, 0.889),
                    (0.019, 0.925),
                ],
                INK,
                9,
            )


def pier(m, key):
    import port_pier as pp

    inner = key == pp.IDS[5]
    m.angles.append((math.atan2(pp.U[1], pp.U[0]), *pp.A))
    full = sh.orient_polygons(sh.Polygon((pp.outlines()[key] - pp.A) @ pp.R.T))
    # Keep the plinth on its existing footprint. The upper setback is visible
    # continuously on the May 2024 last returns. No change to driving level.
    prism(m, full, -0.86, pp.DECK, pp.CLAY, "brick", roof=(154, 145, 129))
    plan = full.intersection(sh.box(-1.676, -40, 24, 9))

    # Transverse ridge continues across the ID seam. Clip the two pitches
    # by a V, avoiding hidden roofs where the returns meet.
    def section(poly, z, axis=None, ridge=None, slope=0):
        prism(
            m,
            poly.simplify(0.004),
            pp.DECK,
            z,
            pp.WALL,
            axis=axis or 0,
            ridge=ridge,
            rise=slope,
            roof=pp.SLATE,
        )

    high = plan.intersection(sh.box(-3, -35, 17, -14.05))
    valley = sh.Polygon(
        [(-5, -40), (17, -40), (17, -19.337), (4.727, -26.493), (-5, -20.823)]
    )
    cross = high.intersection(valley)
    # Both gables fall in opposite directions from the 19.3 m ridge.
    section(cross, 19.326, 1, -26.493, 0.871)
    section(high.difference(valley), 19.326, 0, 4.727, 0.508)
    low = plan.intersection(sh.box(-3, -14.05, 25, 10))
    if inner:
        # Three distinct elements around the court, including the lower
        # transverse passage below the first bay on the north range.
        entry = low.intersection(sh.box(-3, -2.17, 1.368, 7))
        low = low.difference(sh.box(-3, -2.17, 1.368, 7))
        section(entry, 8.763, 1, 0.57, 0.522)
        section(low.intersection(sh.box(-2, -15, 10, 8)), 15.257, 0, 4.912, 0.525)
        section(low.intersection(sh.box(10, -15, 25, 8)), 12.277)
    else:
        section(low, 15.558, 0, 4.912, 0.531)
    # Road return and southern cross face. Put no balconies through the
    # east party wall of the two matching parcels.
    for a, b in pairwise(full.exterior.coords):
        if a[0] < -3.57 and b[0] < -3.57 or a[1] < -31.31 and b[1] < -31.31:
            from precinct_north import frame

            w = frame(m, a, b)
            for z in (1.134, 2.27, 3.217):
                m.box(0, -0.057, z, w, 0.116, 0.196, pp.TRIM, "paint")
            if w > 2.1:
                for x in np.linspace(
                    -w * 0.5 + 0.954, w * 0.5 - 0.954, max(1, round(w / 3.281))
                ):
                    m.box(x, -0.093, 0.767, 1.126, 0.121, 1.371, pp.IVORY, "paint")
                    for j in range(11):
                        m.box(
                            x,
                            -0.169,
                            0.837 + j * 0.108,
                            0.963,
                            0.061,
                            0.045,
                            pp.STEEL,
                            "paint",
                        )
            m.angles.pop()
    if inner:
        pp.front(m, np.array([-1.676, -2.17]), np.array([-1.676, -6.90]), 11.85, 8)
        pp.front(m, np.array([6.44, -31.405]), np.array([12.59, -31.444]), 15.02, 9)
        pp.front(m, np.array([12.61, -14.05]), np.array([12.66, -6.891]), 11.81, 9)
        pp.front(m, np.array([12.66, -6.891]), np.array([21.457, -6.889]), 11.78, 9)
    else:
        for lo, hi, z in ((-31.36, -14.05, 15.17), (-14.05, -6.915, 11.87)):
            pp.front(m, np.array([-1.676, hi]), np.array([-1.676, lo]), z, 9)

        pp.front(m, np.array([-1.676, -31.377]), np.array([6.436, -31.409]), 15.026, 8)
        m.angles.append((-math.pi * 0.5, -3.491, -19.131))
        pp.railing(m, 0, 0, pp.DECK, 24.399)
        m.angles.pop()
    m.angles.pop()


def build(m, key):
    if key in REPLACE:
        pier(m, key)
    else:
        site = QuayLink(rows()[key], REGISTER[key])
        site.terrace()
        for role, parts in site.parts.items():
            m.parts[role].extend(parts)
