"""East Park Pavilion. The glazed entrance's ridge hits the south corner of the plan."""

import math

import numpy as np

TEAL = (19, 146, 121)
TRIM = (235, 233, 215)
TILE = (145, 87, 60)
BRICK = (160, 76, 51)
GLASS = (51, 88, 94)


def pavilion(m, r):
    if r["id"] != "way/27343029":
        raise ValueError("Pavilion outline changed")
    z = r["ground"]
    a, b, c, d, e, f, _ = np.asarray(r["outline"][0])
    # Centre valley between the two glazed ends. Heights follow one-metre EA
    # profiles across both hips. The photograph shows a slotted south vent.
    v = b + (c - b) * 0.55
    chain = [a, b, v, c, d, e, f, a]
    heights = [2.85, 5.64, 2.85, 5.78, 2.85, 2.85, 2.85, 2.85]
    ridge = [(-825.7, 1359.65, z + 7.24), (-816.5, 1360.12, z + 7.23)]
    rim = [(*p, z + h) for p, h in zip(chain, heights, strict=True)]
    for k in range(7):
        high = (
            [ridge[1], ridge[0]]
            if k == 4
            else ridge
            if k == 6
            else [ridge[int(k == 5)]]
        )
        m.poly([rim[k], rim[k + 1], *high], TILE, "tile")

    for i, (p, q, h, j) in enumerate(zip(chain, chain[1:], heights, heights[1:])):
        u = q - p
        w = np.linalg.norm(u)
        m.angles.append((math.atan2(u[1], u[0]), *p))

        def box(x, y, base, width, depth, height, color=TEAL):
            m.box(x, y, z + base, width, depth, height, color, "paint")

        def strip(x0, x1, bottom, top, color, role, y=0):
            m.poly(
                [
                    (x0, y, z + bottom),
                    (x1, y, z + bottom),
                    (x1, y, z + top),
                    (x0, y, z + top),
                ],
                color,
                role,
            )

        def rake(x0, t0, x1, t1, y, thick):
            m.poly(
                [
                    (x0, y, z + t0 - thick),
                    (x1, y, z + t1 - thick),
                    (x1, y, z + t1),
                    (x0, y, z + t0),
                ],
                TEAL,
                "paint",
            )

        glazed = i < 4
        sill = 0.44 if glazed else 0.82
        door = i == 3
        if door:
            sill = 0.04
        strip(0, w, -0.15, sill, BRICK, "brick")
        m.poly(
            [(0, 0, z + sill), (w, 0, z + sill), (w, 0, z + j), (0, 0, z + h)],
            GLASS if glazed else TRIM,
            "glass" if glazed else "paint",
        )
        # Continuous fascia follows both gable returns.
        rake(0, h, w, j, -0.12, 0.17)
        m.poly(
            [(0, -0.12, z + h), (w, -0.12, z + j), (w, 0, z + j), (0, 0, z + h)],
            TILE,
            "tile",
        )
        m.poly(
            [
                (0, 0, z + h - 0.17),
                (w, 0, z + j - 0.17),
                (w, -0.12, z + j - 0.17),
                (0, -0.12, z + h - 0.17),
            ],
            TRIM,
            "paint",
        )
        if glazed:
            count = round(w / 1.39)
            for x in np.linspace(0, w, count + 1):
                box(x, -0.031, 0, 0.11, 0.13, h + (j - h) * x / w - 0.05)
            for level in (sill, 2.27, 2.74, 3.47, 4.25, 5.01):
                t = max(0, (level - 2.74) / (max(h, j) - 2.85))
                width = w * (1 - t)
                box(
                    width / 2 if h > j else w - width / 2,
                    -0.041,
                    level,
                    width,
                    0.08,
                    0.064,
                )
            if door:
                box(w / count, -0.117, 0.84, 0.03, 0.06, 0.41, TRIM)
        else:
            n = round(w / 3.3)
            for x in (np.arange(n) + 0.5) * w / n:
                strip(x - 0.87, x + 0.87, 1.0, 2.48, GLASS, "glass", -0.018)
                for dx in np.linspace(-0.87, 0.87, 5):
                    box(x + dx, -0.046, 0.98, 0.054, 0.079, 1.53, TRIM)
                for level in (0.95, 1.49, 2.05, 2.45):
                    box(x, -0.051, level, 1.81, 0.084, 0.061, TRIM)
            for x in (0.12, w - 0.12):
                box(x, -0.069, 0, 0.09, 0.1, 2.8)
        if i == 4:
            x = 3.33
            base = z + 3.31
            l = (x - 1.08, 0.3, base)
            right = (x + 1.08, 0.3, base)
            top = (x, 0.3, base + 1.05)
            end = (x, 2.08, base + 1.05)
            m.poly([l, right, top], (27, 76, 67), "paint")
            m.poly([l, top, end], TILE, "tile")
            m.poly([top, right, end], TILE, "tile")
            rake(x - 1.12, 3.32, x, 4.42, 0.26, 0.09)
            rake(x, 4.42, x + 1.12, 3.32, 0.26, 0.09)
            for k in range(11):
                box(x, 0.287, 3.31 + k * 0.083, 2.09 - 0.17 * k, 0.052, 0.045)
            box(x, 0.28, 3.22, 2.22, 0.095, 0.085, TRIM)
        m.angles.pop()
