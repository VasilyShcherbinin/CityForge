"""Photo-based street elevations for Terminus Terrace. ENU metres above datum."""

import itertools
import json

import numpy as np
import shapely as sh
from empress import FRAME, Block
from marina_street import DARK, V2, WHITE, edge

# Ordered by address, not by way ID.
HOUSES = (
    368690486,
    368690487,
    368690488,
    368690485,
    368689307,
    368689305,
    368689304,
    368689301,
    368688979,
    368688905,
    368688591,
    368687880,
)
RED = (159, 80, 59)


def terrace(m, w, z, number):
    p = m.panel
    # Cover the old 0.63m Juliet shelf and alternating doors. The new
    # projecting rooms carry balconies with accessible paired doors.
    f = 0.681
    p(w / 2, z - 0.87, w, 9.27, 0.692, f, RED, "brick")
    p(w / 2, z + 8.23, w, 0.175, 0.87, 0.854, FRAME, "metal")
    p(w / 2, z + 8.4, w, 0.08, 0.78, 0.762, (118, 86, 64), "clay")
    a, b = w * 0.231, w * 0.716
    left, right = w * 0.423, w - 0.087
    center = (left + right) / 2
    p(center, z - 0.87, right - left, 3.89, 1.13, 1.795, RED, "brick")
    p(center, z + 3.01, right - left + 0.04, 0.092, 1.19, 1.865, (188, 175, 154))
    m.window(center, z + 0.829, 1.34, 1.29, 1.8, 2, trim=WHITE)
    for x in [left + 0.099, right - 0.099]:
        p(x, z + 3.01, 0.198, 1.197, 1.154, 1.817, RED, "brick")
        p(x, z + 4.19, 0.225, 0.073, 1.18, 1.831, (120, 83, 66), "brick")
    for x in np.linspace(left + 0.25, right - 0.25, 16):
        p(x, z + 3.09, 0.034, 0.958, 0.041, 1.789, DARK, "metal")
    for y in (3.179, 4.036):
        p(center, z + y, right - left - 0.21, 0.058, 0.064, 1.801, DARK, "metal")

    # White soffit below the tiled porch roof and a glazed upper door panel.
    paint = (110, 47, 47) if number in (53, 58, 59) else (90, 66, 55)
    p(a, z - 0.033, 1.15, 2.307, 0.149, 0.797, WHITE, "paint")
    p(a, z, 1.045, 2.226, 0.078, 0.847, paint, "paint")
    p(a, z + 1.017, 0.78, 1.093, 0.059, 0.884, (52, 64, 74), "glass")
    p(a, z + 0.779, 0.317, 0.065, 0.039, 0.907, (165, 152, 121), "metal")
    p(a, z - 0.538, 1.34, 0.602, 1.13, 1.722, (160, 152, 143))
    p(left / 2, z + 2.385, left, 0.127, 1.245, 1.862, WHITE)
    m.poly(
        [
            (0, -1.876, z + 2.495),
            (left, -1.876, z + 2.495),
            (left, -0.64, z + 2.967),
            (0, -0.64, z + 2.967),
        ],
        (118, 81, 59),
        "tile",
    )
    p(left / 2, z + 2.411, left, 0.122, 0.088, 1.9, FRAME, "metal")

    for i, x in enumerate((a, b)):
        m.window(
            x,
            z + (3.103 if i else 3.778),
            1.39,
            2.104 if i else 1.429,
            0.694,
            2,
            trim=WHITE,
        )
        y = z + 5.218

        # Solid pale spandrel inside an arched red brick soldier course.
        def arc(t, r, x=x, y=y):
            return x + r * np.cos(t), -0.731, y + r * np.sin(t)

        for t, u in itertools.pairwise(np.linspace(0, np.pi, 19)):
            m.poly([(x, -0.731, y), arc(t, 0.695), arc(u, 0.695)], WHITE)
            m.poly(
                [arc(t, 0.695), arc(t, 0.824), arc(u, 0.824), arc(u, 0.695)],
                (181, 92, 62),
                "brick",
            )
    m.window(b, z + 6.795, 1.367, 1.299, 0.695, 2, trim=WHITE)
    p(0.054, z - 0.354, 0.072, 8.71, 0.142, 0.809, FRAME, "metal")


def keep(m, w, z):
    p = m.panel
    span = (w - 1) / 8
    frame = (46, 80, 107)
    # The University photo locates the entrance under the last arch.
    # Re-glaze the fourth bay across the old door.
    old = 0.5 + 3.5 * span
    p(old, z - 0.013, span - 0.488, 3.51, 0.155, 0.174, (53, 108, 138), "glass")
    for x in np.linspace(old - span / 2 + 0.26, old + span / 2 - 0.26, 7):
        p(x, z, 0.057, 3.51, 0.055, 0.208, frame, "paint")
    for h in [1.15, 3.5]:
        p(old, z + h, span - 0.51, 0.084, 0.106, 0.235, frame, "paint")
    x = 0.5 + 7.5 * span
    p(x, z - 0.154, span - 0.514, 2.91, 0.176, 0.184, frame, "paint")
    for dx in [-1.676, -0.579, 0.579, 1.676]:
        p(x + dx, z + 0.14, 1.019, 2.37, 0.076, 0.219, (41, 55, 68), "glass")
    for dx in [-0.153, 0.153]:
        p(x + dx, z + 0.72, 0.049, 0.74, 0.095, 0.285, (154, 166, 174), "metal")
    p(x, z - 0.413, 3.45, 0.47, 1.273, 1.256, (166, 159, 151))

    def hood(t, d):
        return (x + 1.58 * np.cos(t), -d, z + 2.758 + 1.148 * np.sin(t))

    for a, b in itertools.pairwise(np.linspace(0, np.pi, 19)):
        m.poly(
            [hood(a, 0.14), hood(a, 1.365), hood(b, 1.365), hood(b, 0.14)],
            frame,
            "paint",
        )
        m.poly(
            [(x, -1.365, z + 2.758), hood(a, 1.365), hood(b, 1.365)],
            (115, 143, 158),
            "glass",
        )
    p(x, z + 2.655, 3.27, 0.225, 1.39, 1.42, (39, 61, 118), "paint")


def build():
    report = json.loads((V2 / "report.json").read_bytes())
    rows = {r["id"]: r for r in report["buildings"] + report["extension"]}
    out = {}
    for i, num in enumerate((*HOUSES, 183445904), 50):
        key = f"way/{num}"
        row = rows[key]
        m = Block()
        site = sh.Polygon(row["outline"][0])
        if num == 183445904:
            keep(m, edge(m, site, [0.34, 1]), row["ground"])
        else:
            terrace(
                m, edge(m, site, [-1, -1] if i < 54 else [-0.315, -1]), row["ground"], i
            )
        out[key] = m
    return out
