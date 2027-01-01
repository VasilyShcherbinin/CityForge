"""EA roof steps on Briton Street and four-bay modern High Street vaults."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from match_briton import balcony
from match_market import BRICK, CREAM, GREY, INK, IRON, METAL, WHITE, doors, glazing
from port_canal import trim
from precinct_north import frame, logo, panel
from west_bugle import zone

GREEN = "way/183691393"
OCEANA = "way/146620412"
LOWER = "way/183691507"
COURT = "way/146620423"
VAULT = "way/183497606"
REPLACE = {OCEANA, LOWER, COURT}
KEYS = REPLACE | {GREEN, VAULT}
DARK = (89, 59, 48)
ASH = (164, 163, 154)
OCHRE = (193, 153, 88)


@lru_cache
def rings():
    return {
        r["id"]: np.array(r["outline"][0])
        for r in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
        if r["id"] in KEYS
    }


def vault(m, q):
    w = frame(m, q[0], q[2])
    trim(m, 0, 0.252, 5.52, w, 15.341, DARK, 0.332, "brick")
    trim(m, 0, 0.253, 20.865, w, 0.711, ASH, 0.381, "ashlar")
    glazing(m, 0, 21.554, w - 0.24, 0.716, 21, IRON, 0.312, 0)
    trim(m, 0, 0.371, 22.337, w, 0.393, GREY, 0.352)
    pitch = w / 4
    for i in range(4):
        x = (i - 1.5) * pitch
        trim(m, x, 0.435, 5.86, pitch - 0.244, 4.208, INK, 0.192)
        if i > 0:
            glazing(m, x, 6.121, pitch - 0.374, 2.885, 3, METAL, 0.464, 0)
            trim(m, x, 0.573, 9.047, pitch - 0.281, 0.953, INK, 0.211)
        else:
            for u in [-0.959, 0.959]:
                trim(m, x + u, 0.547, 5.894, 0.128, 1.361, IRON, 0.116)
        if i == 3:
            doors(m, x - 1.632, 6.056, 1.319, 2.876, 1)
            logo(m, "61 - 64", x + 0.057, 0.614, 8.372, 1.418, 0.457, GREY, WHITE)
            for u in [-0.44, 0.118, 0.676, 1.234]:
                trim(m, x + u, 0.573, 6.786, 0.367, 0.159, METAL, 0.152)
            trim(m, x + 1.531, 0.718, 6.246, 0.491, 1.221, (141, 44, 32), 0.342)
        trim(m, x - pitch / 2 + 0.116, 0.618, 5.48, 0.294, 4.736, ASH, 0.501, "brick")
        # Concrete arc over each aperture.
        for a, b in pairwise(np.linspace(-1, 1, 17)):
            m.poly(
                [
                    (x + t * pitch * 0.5, -0.649, z)
                    for t, z in [
                        (a, 9.959 - 0.512 * a * a),
                        (b, 9.959 - 0.512 * b * b),
                        (b, 10.633),
                        (a, 10.633),
                    ]
                ],
                ASH,
                "ashlar",
            )
        trim(m, x, 0.891, 10.319, 3.168, 10.377, INK, 0.715)
        for f in range(3):
            z = 10.41 + 3.383 * f
            glazing(m, x, z + 1.318, 2.987, 1.986, 2, IRON, 0.937, 0.678)
            panel(m, x, 0.946, z + 0.123, 2.92, 1.132, (47, 55, 65))
            trim(m, x, 1.014, z + 0.115, 0.053, 3.12, IRON, 0.13)
            if (i, f) in [(0, 0), (1, 0), (3, 0), (3, 2)]:
                for side in [-1, 1]:
                    u = x + side * 0.739
                    m.poly(
                        [
                            (u - 0.712, -1.331, z + 2.637),
                            (u + 0.712, -1.331, z + 2.637),
                            (u + 0.712, -0.977, z + 3.282),
                            (u - 0.712, -0.977, z + 3.282),
                        ],
                        (133, 149, 152),
                        "glass",
                    )
                trim(m, x, 1.338, z + 2.602, 2.989, 0.069, INK)
        trim(m, x, 0.981, 20.64, 3.371, 0.231, ASH, 0.823)
    m.angles.pop()
    w = frame(m, q[2], q[3])
    trim(m, 0, 0.172, 5.511, w, 9.682, DARK, 0.226, "brick")
    trim(m, -6.49, 0.179, 15.19, 11.734, 5.781, DARK, 0.258, "brick")
    for z in [14.052, 18.122]:
        trim(m, -9.38, 0.268, z, 0.577, 0.642, ASH)
        panel(m, -9.38, 0.285, z + 0.037, 0.478, 0.556, INK)
    m.angles.pop()


def greenwich(m, q):
    for i, j in [(0, 1), (4, 5), (8, 9)]:
        w = frame(m, q[i], q[j])
        trim(m, 0, 0.172, 3.63, w, 4.134, CREAM, 0.229, "ashlar")
        for idx, x in enumerate(
            np.linspace(-w / 2 + 1.516, w / 2 - 1.516, 4 if i != 4 else 3)
        ):
            c = [WHITE, BRICK, CREAM, OCHRE][(i // 4 + idx) % 4]
            width = w / (4 if i != 4 else 3)
            trim(
                m,
                x,
                0.281,
                7.696,
                width,
                9.47,
                c,
                0.224,
                "brick" if c == BRICK else "paint",
            )
            glazing(m, x, 5.236, 1.627, 1.699, 2)
            for f in range(3):
                z = 7.826 + 3.059 * f
                if idx % 2 == 0:
                    glazing(m, x, z + 0.188, 2.128, 2.452, 3, WHITE, 0.369, 0)
                    balcony(m, x, z, 2.752, 1.277)
                else:
                    for u in [-0.695, 0.695]:
                        glazing(
                            m, x + u, z + 0.761, 1.026, 1.476, 1, WHITE, 0.364, 0.68
                        )
        trim(m, 0, 0.445, 17.106, w, 0.138, IRON, 0.412)
        trim(m, 0, 0.362, 7.582, w, 0.17, WHITE, 0.263)
        m.angles.pop()


def cuts(key):
    # X breaks, then northing breaks and absolute roof heights in that strip.
    if key == LOWER:
        return [(-860, -824, [(227.71, 15.45), (236.91, 20.44), (400, 23.311)])]
    if key == COURT:
        return [
            (-890, -882.11, [(300, 24.17), (400, 21.142)]),
            (-882.11, -866.67, [(295, 24.273), (400, 25.41)]),
            (-866.67, -850, [(400, 21.148)]),
        ]
    return [
        (-840, -816, [(206, 18.81), (218, 21.778), (240, 18.91), (400, 22.04)]),
        (-816, -804, [(208, 19.13), (400, 22.04)]),
        (-804, -799, [(243.5, 16.085), (400, 24.49)]),
        (-799, -788.8, [(400, 24.36)]),
        (-788.8, -777, [(211, 19.013), (239, 22.09), (400, 33.918)]),
        (-777, -769, [(207, 19.33), (217, 22.343), (241, 24.32), (400, 33.06)]),
        (
            -769,
            -755,
            [(207, 21.44), (216, 24.46), (228, 26.44), (241, 29.83), (400, 30.09)],
        ),
        (-755, -748, [(219, 27.68), (229, 30.158), (241, 32.04), (400, 35.74)]),
        (-748, -739.4, [(226, 32.27), (240, 35.628), (400, 35.62)]),
        (-739.4, -718, [(244, 37.98), (400, 42.761)]),
    ]


def apartment_light(m, x, z, w, h, cols, rim, d, rail):
    """Retain the sill and four reveals, share one painted surface between panes."""
    left = x - w / 2
    right = x + w / 2
    panel(m, x, d, z, w, h, rim)
    pitch = (w - 0.086) / cols
    for i in range(cols):
        u = left + 0.043 + pitch * (i + 0.5)
        panel(
            m,
            u,
            d + 0.006,
            z + 0.061,
            pitch - 0.041,
            h - 0.122,
            (71 + 6 * (i % 2), 86, 95),
            "glass",
        )
    panel(m, x, d + 0.012, z + rail * h, w, 0.046, rim)
    for a, b in pairwise(
        [(left, z), (right, z), (right, z + h), (left, z + h), (left, z)]
    ):
        m.poly(
            [
                (a[0], -0.132, a[1]),
                (b[0], -0.132, b[1]),
                (b[0], -d, b[1]),
                (a[0], -d, a[1]),
            ],
            rim,
            "paint",
        )
    trim(m, x, d + 0.102, z - 0.073, w + 0.051, 0.071, rim, 0.154)


def flats(m, key, q):
    poly = sh.Polygon(q)
    rows = cuts(key)
    base = {OCEANA: 4.179, LOWER: 4.031, COURT: 5.479}[key]
    zones = []
    for x0, x1, strip in rows:
        y0 = 180
        for y1, top in strip:
            bounds = (x0, y0, x1, y1)
            zone(m, poly, bounds, base - 2.671, top, top, BRICK)
            zones.append((sh.box(*bounds), top))
            y0 = y1
    for num, (a, b) in enumerate(pairwise(q)):
        length = np.linalg.norm(b - a)
        if length < 1.396:
            continue
        u = (b - a) / length
        # Break long stretches at height changes, retaining the original plane.
        cells = max(1, round(length / 3.71))
        width = length / cells
        w = frame(m, a, b)
        for j in range(cells):
            x = (j + 0.5) * width - w / 2
            pt = sh.Point(a + u * (x + w * 0.5))
            top = next(h for area, h in zones if area.covers(pt))
            if key == OCEANA and num == 22:
                tone = (
                    WHITE
                    if j in (3, 4, 6, 7, 9, 10, 11, 12, 13, 14, 16, 18, 19, 22)
                    else BRICK
                )
            elif key == LOWER:
                tone = WHITE if num in (1, 5, 9, 13, 15, 17, 34, 35) else BRICK
            else:
                tone = WHITE if (num + j) % 5 in (0, 1) else BRICK
            trim(
                m,
                x,
                0.137,
                base - 1.169,
                width,
                top - base + 1.165,
                tone,
                0.201,
                "brick" if tone == BRICK else "paint",
            )
            trim(m, x, 0.443, top - 0.142, width, 0.155, GREY, 0.467)
            stories = max(2, round((top - base) / 3.065))
            step = (top - base) / stories
            projected = width > 2.811 and (
                (num + j) % 3 == 1 or (num == 22 and j in [2, 5, 8, 15, 17])
            )
            trim(m, x, 0.17, base - 1.09, width, step + 1.064, ASH, 0.16, "ashlar")
            if width > 3 and j % 5 == 2:
                doors(m, x, base, width * 0.596, step * 0.823, 2)
            else:
                apartment_light(
                    m,
                    x,
                    base + step * 0.266,
                    width * 0.548,
                    step * 0.511,
                    2,
                    IRON,
                    0.21,
                    0.797,
                )
            for level in range(1, stories):
                z = base + level * step
                if projected:
                    apartment_light(
                        m,
                        x,
                        z + 0.203,
                        width * 0.717,
                        step * 0.781,
                        3,
                        IRON,
                        0.211,
                        0.823,
                    )
                    balcony(m, x, z, width * 0.957, 1.313)
                elif width > 2.922 and (num + j) % 2:
                    for offset in [-0.212, 0.212]:
                        apartment_light(
                            m,
                            x + width * offset,
                            z + step * 0.301,
                            width * 0.241,
                            step * 0.436,
                            1,
                            IRON,
                            0.185,
                            0.671,
                        )
                else:
                    apartment_light(
                        m,
                        x,
                        z + step * 0.287,
                        width * 0.472,
                        step * 0.51,
                        2,
                        IRON,
                        0.181,
                        0.778,
                    )
        m.angles.pop()


def build(m, key):
    q = rings()[key]
    if key == VAULT:
        vault(m, q)
    elif key == GREEN:
        greenwich(m, q)
    else:
        flats(m, key, q)
