"""North end of Above Bar, east side. Work in each surveyed party-wall span."""

import math

import numpy as np

WHITE = (236, 231, 212)
DARK = (45, 45, 48)
BLUE = (54, 103, 167)
RED = (156, 68, 50)
PANE = (66, 85, 99)
SALMON = (187, 95, 67)
STONE = (177, 169, 146)


def terrace(m, r, j, letters):
    p, q = np.asarray(r["outline"][0][:2])
    dx, dy = q - p
    w = math.hypot(dx, dy)
    m.angles.append((math.atan2(dy, dx), *((p + q) / 2)))
    # The east shop plinth stands above the footway, most clearly at Crew.
    z = r["eye_ground"] - 0.09
    top = (
        r["ground"]
        - z
        + {235: 9.70, 236: 8.46, 238: 9.38, 239: 11.84, 240: 8.35, 241: 8.26}[j]
    )
    classic = j == 239
    colour = {
        235: RED,
        236: RED,
        238: (148, 75, 51),
        239: (121, 65, 54),
        240: (219, 212, 183),
        241: WHITE,
    }[j]

    def bar(x, b, width, height, c=WHITE, y=0.245, depth=0.055, role="paint"):
        m.box(x, -y, z + b, width, depth, height, c, role)

    def window(x, b, width, height, c=WHITE, n=2, rails=1):
        u, v = x - width / 2, x + width / 2
        m.poly(
            [
                (u, -0.202, z + b),
                (v, -0.202, z + b),
                (v, -0.202, z + b + height),
                (u, -0.202, z + b + height),
            ],
            PANE,
            "glass",
        )
        for a in np.linspace(u, v, n + 1):
            bar(a, b, 0.049, height, c)
        for h in np.linspace(b, b + height, rails + 2):
            bar(x, h - 0.024, width + 0.05, 0.048, c)
        bar(x, b - 0.084, width + 0.14, 0.076, c, 0.26, 0.147)

    def sign(text, width, b, h, x=0, ink=None):
        m.angles.append((0, x, 0))
        start = len(m.parts["plain"])
        letters(m, text, width, z + b, h, 0.36)
        if ink is not None:
            for i in range(start, len(m.parts["plain"])):
                m.parts["plain"][i] = (m.parts["plain"][i][0], ink)
        m.angles.pop()

    bar(0, 0, w, top, colour, 0.081, 0.218, "brick" if j <= 239 else "paint")
    bar(0, top - 0.1, w + 0.03, 0.125, DARK if j == 236 else STONE, 0.18, 0.23)
    if classic:
        # Former White House. Keep the fanlight divisions and the bank's
        # five-axis brick upper facade, with the later dark painted portico.
        step = w / 5.55
        bar(0, 0, w, 4.88, DARK, 0.181, 0.032)
        for col in range(-2, 3):
            x = col * step
            for b in (5.22, 8.48):
                window(x, b, 1.06, 2.16, WHITE, 3, 3)
                bar(x, b + 2.2, 1.21, 0.23, SALMON, 0.225, 0.058, "brick")
            if col == 2:
                bar(x, 0.03, 1.38, 2.57, (51, 39, 33))
                bar(x, 2.61, 1.42, 1.42, WHITE)
                sign("CAFE PARFAIT", 1.56, 3.32, 0.23, x, DARK)
            else:
                window(x, 0.14, 1.44, 3.86, DARK, 3, 2)
            if col < 2:
                m.lathe(
                    x + step / 2,
                    -0.42,
                    [
                        (0.259, z),
                        (0.259, z + 0.18),
                        (0.224, z + 0.23),
                        (0.189, z + 3.69),
                        (0.218, z + 3.73),
                        (0.218, z + 3.84),
                        (0.286, z + 4.04),
                    ],
                    DARK,
                    16,
                )
                bar(x + step / 2, 4.04, 0.61, 0.102, DARK, 0.426, 0.59)
        m.parts["paint"].extend(m.parts.pop("Castle"))
        bar(0, 4.16, w, 0.73, DARK, 0.357, 0.383)
        bar(0, 4.86, w + 0.055, 0.165, DARK, 0.378, 0.621)
        bar(0, 5.84, 1.97, 0.048, DARK, 0.423)
        for x in np.linspace(-0.93, 0.93, 13):
            bar(x, 5.0, 0.023, 0.84, DARK, 0.423)
        # The pediment is a shallow raised edge, with the original roof behind.
        edge = top - 1.0
        bar(0, edge - 0.21, w, 0.235, STONE, 0.226, 0.31)
        for y, winding in [(-0.302, 1), (0.024, -1)]:
            m.poly(
                [
                    (-w / 2, y, z + edge),
                    (w / 2, y, z + edge),
                    (0, y, z + top + 0.27),
                ][::winding],
                colour,
                "brick",
            )
        for s in [-1, 1]:
            x = s * w / 2
            m.poly(
                [
                    (x, -0.313, z + edge + 0.15),
                    (0, -0.313, z + top + 0.36),
                    (0, 0.024, z + top + 0.36),
                    (x, 0.024, z + edge + 0.15),
                ][:: int(-s)],
                STONE,
                "paint",
            )
            m.poly(
                [
                    (x, -0.313, z + edge),
                    (0, -0.313, z + top + 0.21),
                    (0, -0.313, z + top + 0.36),
                    (x, -0.313, z + edge + 0.15),
                ][:: int(-s)],
                WHITE,
                "paint",
            )
    else:
        if j in (235, 236, 238):
            count = {235: 4, 236: 3, 238: 2}[j]
            for x in np.linspace(-w / 2 + 1.04, w / 2 - 1.04, count):
                window(x, 3.96, 1.05, 1.55)
                window(x, top - 2.33, 1.05, 1.41)
        elif j == 240:
            window(0, 3.35, 1.36, 1.21)
            window(0, 5.22, 1.36, 2.02, WHITE, 2, 2)
            bar(-w * 0.33, top - 0.45, 0.61, 1.56, DARK, -0.79, 0.69)
            bar(-w * 0.33, top + 1.05, 0.74, 0.11, STONE, -0.79, 0.77)
        else:
            window(0, 4.02, w - 1.55, 2.89, WHITE, 5, 2)
            for s in [-1, 1]:
                bar(s * (w / 2 - 0.28), 3.36, 0.34, top - 3.83, WHITE, 0.265, 0.199)
            bar(0, top - 0.59, w, 0.185, WHITE, 0.262, 0.25)
        left = -w / 2
        right = w / 2
        if j == 235:
            # Historic entrance sits on the edge adjoining Tudor Buildings.
            right -= 2.29
            x = w / 2 - 1.145
            bar(x, 0.04, 2.22, 2.72, WHITE)
            bar(x, 0.08, 0.032, 2.58, STONE, 0.306)
            for side in [-1, 1]:
                bar(x + side * 0.18, 1.23, 0.12, 0.066, DARK, 0.308)
            bar(x, 2.7, 2.27, 0.61, DARK, 0.276, 0.126)
            sign("WIGGLE", 2.18, 3.0, 0.38, x, (220, 190, 125))
        width = right - left
        x = (left + right) / 2
        paint = {235: (161, 181, 200), 236: DARK, 238: WHITE, 240: WHITE, 241: BLUE}[j]
        bar(x, 0.04, width, 0.48, paint)
        window(x, 0.46, width - 0.18, 2.19, paint, 4, 0)
        bar(x, 2.66, width, 0.72, paint, 0.273, 0.141)
        title = {
            235: "NAILS",
            236: "",
            238: "MIKE'S NEWS",
            240: "CREW",
            241: "BLUE ISLAND",
        }[j]
        if title:
            sign(title, width, 3.02, 0.44, x, {235: RED, 238: RED, 240: DARK}.get(j))
        if j == 240:
            for s in [-1, 1]:
                bar(s * (w / 2 - 0.19), 0.41, 0.104, 2.2, RED, 0.296)
            bar(0, 0.32, width - 0.21, 0.073, RED, 0.298)
    m.angles.pop()
