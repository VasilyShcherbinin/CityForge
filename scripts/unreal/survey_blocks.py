"""Interpret distinct roof plates in the 1 m survey, clipped to the mapped footprint.
Heights are relative to the same ODN site datum as the parent. Dimensions in metres.
"""

import itertools
import math

import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate
from union_castle import Geometry

CREAM = (191, 184, 166)
ZINC = (114, 121, 123)
PALE = (196, 196, 187)
RUST = (151, 76, 55)
RED = (155, 87, 68)
FRAME = (46, 56, 61)
STONE = (159, 153, 143)
GLAZE = (74, 99, 112)
COPING = (120, 124, 126)
PLANT = (128, 134, 134)


def rect(x, y, w, d, angle=0):
    return translate(rotate(sh.box(-w / 2, -d / 2, w / 2, d / 2), angle), x, y)


def layers():
    # Top of plate, mask (None = whole site), storeys, facade treatment.
    # Overlap denotes stacked storeys. Clip each mask to the previous plate.
    police = rect(-1821.76, 1212.91, 64.85, 16.95, -32.68)
    custody = rect(-1829.6, 1200, 73, 51, -32.68)

    def local(x, y, angle):
        def plate(u, v, width, depth):
            return translate(
                rotate(rect(u, v, width, depth), angle, origin=(0, 0)), x, y
            )

        return plate

    q = local(-1209.27, 1224.86, 7.55)
    w = local(90.94, 1462.45, -7)
    a = local(-795.89, 535.38, -9.89)
    m = local(-1282.83, 704.76, -38)
    return {
        190710068: [
            (3.89, None, 1, "base"),
            (7.94, custody, 1, "base"),
            (30.35, police, 6, "police"),
            (33.36, rect(-1844.4, 1223.8, 12.1, 8.4, -32.68), 0, "plant"),
        ],
        58951144: [
            (17.41, None, 5, "nelson"),
            (52.55, sh.box(-1701, 1416.4, -1656, 1436), 10, "nelson"),
            (58.84, rect(-1675.2, 1424, 14.1, 11.8, -1), 0, "plant"),
        ],
        27047638: [
            (7.82, None, 2, "campus"),
            (15.63, sh.box(-780, 1446, -695.4, 1473), 2, "campus"),
            (22.94, sh.box(-765, 1446, -695.4, 1473), 2, "campus"),
            (25.92, rect(-729, 1461, 61, 5, 1), 0, "plant"),
        ],
        102693103: [
            (11.87, None, 3, "campus"),
            (20.76, sh.box(-770, 1312, -705, 1373), 2, "campus"),
            (34.04, rect(-720.6, 1353, 16.9, 40.4, 2.2), 4, "campus"),
            (38.82, rect(-717.6, 1352, 7.8, 12.8, 2.2), 0, "plant"),
        ],
        183772303: [
            (12.33, None, 3, "office"),
            (21.33, rect(-848.75, 463, 14.75, 40, -10.56), 3, "office"),
            (25.7, rect(-847, 467, 12, 4.5, -10.56), 0, "plant"),
        ],
        154314195: [
            (8.57, None, 2, "residential"),
            (13.35, sh.box(-310, 717, -255, 760), 1, "residential"),
            (16.66, sh.box(-310, 733, -271, 760), 1, "residential"),
        ],
        396969575: [
            (12.34, None, 3, "bar"),
            (18.94, sh.box(-986, 1355, -951, 1372.6), 2, "bar"),
            (29.78, sh.box(-974, 1355, -958.7, 1372), 3, "bar"),
            (33.65, sh.box(-971.5, 1355, -958, 1364.9), 1, "bar"),
        ],
        162608555: [
            (3.86, None, 1, "shop"),
            (10.98, sh.box(-1001.8, 760, -980, 781.9), 2, "brick"),
        ],
        251422068: [
            (6.94, None, 2, "shop"),
            (13.46, sh.box(-1016.3, 1160, -990, 1174), 2, "brick"),
        ],
        153725117: [
            (3.78, None, 1, "shop"),
            (12.66, sh.box(-820, 811.6, -799, 823), 2, "brick"),
        ],
        815529595: [
            (3.39, None, 1, "shop"),
            (7.66, sh.box(690, 310, 702, 323), 1, "brick"),
            (10.91, sh.box(690, 310, 702, 319), 1, "brick"),
        ],
        815259851: [
            (3.76, None, 1, "shop"),
            (7.89, rect(744, 147, 10.2, 12, -24), 1, "brick"),
        ],
        10759077: [
            (29.55, None, 8, "quilter"),
            (34.12, q(-4, 0, 34.2, 65).union(q(0, 0, 33.4, 26)), 1, "quilter"),
            (38.53, q(-6.55, 0, 12.9, 65).union(q(-0.55, 0, 24.1, 24)), 1, "quilter"),
            (40.98, q(-2, 0, 19.5, 15.4), 0, "plant"),
        ],
        1236619559: [
            (5.42, None, 1, "shed"),
            (8.22, w(-3, 6.5, 68, 73), 1, "shed"),
            (12.45, w(-5.6, -6.7, 42, 49.4), 1, "shed"),
            (17.56, w(5.9, 1.7, 22.4, 20.5), 1, "shed"),
        ],
        96923106: [
            (16.34, None, 6, "austen"),
            (19.1, a(0, -16, 32, 53), 1, "austen"),
            (24.3, a(0, -21, 32, 46), 2, "austen"),
        ],
        1116357734: [(18.18, None, 5, "moxy"), (26.96, m(-11, 0, 56, 24), 3, "moxy")],
    }


STYLES = {
    "austen": ("buff", (195, 165, 117), 2.49, 0.57),
    "moxy": ("plain", (86, 89, 94), 3.18, 0.61),
    "shed": ("paint", (132, 135, 135), 5.5, 0.72),
    "base": ("brick", RUST, 4.3, 0.39),
    "police": ("ashlar", CREAM, 2.9, 0.78),
    "office": ("stone", STONE, 3.24, 0.70),
    "campus": ("plain", PALE, 3.55, 0.915),
    "residential": ("brick", RED, 3.06, 0.52),
    "bar": ("plain", (183, 177, 164), 3.24, 0.68),
    "brick": ("brick", (139, 84, 61), 2.67, 0.55),
    "shop": ("buff", (183, 149, 104), 3.8, 0.77),
    "nelson": ("plain", (184, 178, 167), 3.02, 0.88),
    "quilter": ("plain", (127, 131, 135), 2.9, 0.91),
    "plant": ("paint", PLANT, 2, 0),
}


class Elevation(Geometry):
    def strip(self, x, z, w, h, d, colour, role="paint", offset=0):
        # Left, bottom, size, projection out from wall. Omit the hidden back.
        y = -offset - d
        self.poly(
            [(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)], colour, role
        )
        if d < 0.026:
            return
        for u in [x, x + w]:
            self.poly(
                [(u, y, z), (u, -offset, z), (u, -offset, z + h), (u, y, z + h)],
                colour,
                role,
            )
        for v in [z, z + h]:
            self.poly(
                [(x, y, v), (x + w, y, v), (x + w, -offset, v), (x, -offset, v)],
                colour,
                role,
            )

    def elevation(self, a, b, z, top, count, style, base):
        w = math.dist(a, b)
        if w < 0.042:
            return
        self.angles = [0, (math.atan2(b[1] - a[1], b[0] - a[0]), *a)]
        role, colour, spacing, fraction = STYLES[style]
        s = self.strip
        self.poly([(0, 0, z), (w, 0, z), (w, 0, top), (0, 0, top)], colour, role)
        s(0, top - 0.14, w, 0.15, 0.141, COPING)
        if style == "shed":
            for x in np.arange(0.17, w - 0.1, 1.54):
                s(x, z, 0.066, top - z - 0.15, 0.091, ZINC)
            if w > 9:
                s(0.4, top - 1.14, w - 0.8, 0.69, 0.034, GLAZE, "glass")
                if base:
                    for x in np.arange(1.42, w - 5.35, 11.3):
                        s(x, z, 4.7, 3.86, 0.082, FRAME)
                        for y in np.arange(0.1, 3.78, 0.26):
                            s(x + 0.09, z + y, 4.52, 0.24, 0.022, ZINC, offset=0.085)
            return
        if style == "plant":
            if w > 1.5:
                s(0.3, z + 0.41, w - 0.6, top - z - 0.87, 0.053, FRAME)
                for h in np.arange(z + 0.56, top - 0.47, 0.23):
                    s(0.29, h, w - 0.58, 0.06, 0.117, ZINC)
            return
        if w < 1.86:
            return
        n = max(1, round((w - 0.32) / spacing))
        pitch = (w - 0.32) / n
        storey = (top - z) / count
        ribbon = style in ("campus", "nelson", "quilter")
        trim = (
            (44, 78, 101)
            if style == "bar"
            else ((176, 179, 175) if style == "campus" else FRAME)
        )
        for j in range(count):
            floor = z + j * storey
            street = (
                base
                and not j
                and style
                in ("shop", "bar", "office", "residential", "quilter", "nelson")
            )
            hh = storey * (0.74 if street or style == "police" else 0.57)
            sill = floor + (0.14 if street else (storey - hh) * 0.55)
            if ribbon or street:
                s(0, sill - 0.158, w, 0.14, 0.14, trim)
                s(0, sill + hh, w, 0.153, 0.122, trim)
            if style == "base" and w > 18:
                for i in range(1, round(w / 4)):
                    s(i * 4, floor, 0.082, storey - 0.18, 0.062, (98, 67, 56), "brick")
                if (b[1] - a[1]) / w > 0.69 and base:
                    mid = w * 0.87
                    s(mid - 4.1, floor, 8.2, 3.54, 0.148, CREAM, "stone")
                    s(
                        mid - 3.84,
                        floor + 0.13,
                        7.68,
                        3.16,
                        0.188,
                        (45, 70, 77),
                        "glass",
                    )
                    for i in range(-3, 4):
                        s(mid + 1.22 * i, floor + 0.1, 0.081, 3.23, 0.257, FRAME)
                    s(mid - 4.1, floor + 3.49, 8.2, 0.195, 2.2, PALE)
                else:
                    for i in np.arange(1.2, w - 2.8, 4):
                        s(i, floor + storey - 0.97, 1.94, 0.56, 0.06, FRAME)
                        s(
                            i + 0.08,
                            floor + storey - 0.90,
                            1.78,
                            0.42,
                            0.077,
                            GLAZE,
                            "glass",
                        )
                continue
            for i in range(n):
                width = pitch * (0.93 if street else fraction)
                x = 0.16 + (i + 0.5) * pitch - width / 2
                if width < 0.45:
                    continue
                glass = np.array(GLAZE) * self.rng.uniform(0.74, 1.19)
                if street and i == n // 2:
                    glass *= 0.64
                s(x, sill, width, hh, 0.063, trim)
                s(
                    x + 0.075,
                    sill + 0.077,
                    width - 0.15,
                    hh - 0.16,
                    0.012,
                    glass,
                    "glass",
                    0.063,
                )
                if not street and self.rng.random() < 0.25:
                    drop = hh * self.rng.uniform(0.17, 0.67)
                    s(
                        x + 0.078,
                        sill + hh - drop,
                        width - 0.156,
                        drop - 0.09,
                        0.009,
                        (126, 136, 135),
                        "plain",
                        0.077,
                    )
                if width > 1.37:
                    s(x + width / 2 - 0.029, sill, 0.058, hh, 0.051, trim, offset=0.062)
                if not ribbon:
                    s(x - 0.05, sill - 0.064, width + 0.1, 0.068, 0.182, ZINC)
                if style == "moxy" and w > 23 and (i == n // 2 - 2 or i == n // 2 + 1):
                    s(
                        x + (-0.23 if i < n // 2 else width + 0.05),
                        floor,
                        0.175,
                        storey,
                        0.167,
                        (165, 35, 95),
                    )
                    if j == count - 1 and not base and i < n // 2:
                        s(
                            x - 0.23,
                            top - 0.39,
                            pitch * 3 + width + 0.44,
                            0.172,
                            0.167,
                            (165, 35, 95),
                        )
                if style == "austen":
                    s(
                        x - 0.144,
                        sill - 0.129,
                        0.136,
                        hh + 0.25,
                        0.146,
                        PALE if i % 3 else FRAME,
                    )
                if style == "police":
                    s(x - 0.135, sill - 0.08, 0.126, hh + 0.17, 0.29, (146, 110, 87))
                if ribbon and i % 3 == 0:
                    s(x - 0.139, floor, 0.134, storey - 0.05, 0.142, PALE)
                if street and i == n // 2:
                    s(x - 0.125, sill + hh + 0.15, width + 0.25, 0.17, 0.94, FRAME)
        if base:
            s(0, z - 0.24, w, 0.34, 0.09, STONE, "stone")

    def plate(self, poly, z, top, n, style, base):
        self.angles = [0]
        for triangle in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            pts = list(sh.orient_polygons(triangle).exterior.coords)[:-1]
            self.poly([(*p, top) for p in pts], (92, 94, 96), "plain")
        # Inferred rooftop plant. Upper wings can hide the lower units.
        if style not in ("plant", "base") and poly.area > 280:
            core = poly.buffer(-2.2)
            if not core.is_empty:
                cx, cy = core.representative_point().coords[0]
                for dx in (-3.0, 0, 3.0):
                    if not core.contains(
                        sh.box(cx + dx - 1.19, cy - 1.5, cx + dx + 1.19, cy + 1.5)
                    ):
                        continue
                    self.box(cx + dx, cy, top, 2.29, 2.8, 0.21, FRAME, "plain")
                    self.box(cx + dx, cy, top + 0.21, 2.18, 2.6, 0.78, PLANT, "paint")
                    for y in np.arange(-1.08, 1.16, 0.19):
                        self.box(
                            cx + dx,
                            cy + y,
                            top + 0.995,
                            1.94,
                            0.121,
                            0.032,
                            FRAME,
                            "paint",
                        )
        for ring in (poly.exterior, *poly.interiors):
            for a, b in itertools.pairwise(ring.coords):
                self.elevation(a, b, z, top, n, style, base)


def build(sites):
    result = {}
    for no, steps in layers().items():
        key = f"way/{no}"
        site = sites[key]
        area = sh.from_wkt(site["geometry"])
        geo = Elevation()
        geo.rng = np.random.default_rng(no)
        base = site["ground"]
        last = 0
        for h, mask, n, style in steps:
            if mask is not None:
                area = area.intersection(mask)
            parts = [p for p in sh.get_parts(area) if p.area > 1.0]
            if not parts:
                raise ValueError(key)
            for poly in parts:
                geo.plate(
                    sh.orient_polygons(poly.simplify(0.04)),
                    base + last,
                    base + h,
                    n,
                    style,
                    last == 0,
                )
            last = h
        result[key] = geo
    return result
