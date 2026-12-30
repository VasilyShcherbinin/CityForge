"""Union Castle House, 100 Canute Road. Dimensions and evidence in UNREAL_DISTRICT.md."""

import itertools
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path("unreal/CityForge/Saved/Union")
ORIGIN = np.array([-491.58, 143.36, 3.49])
STONE = (207, 198, 178)
PALE = (224, 220, 205)
BRICK = (179, 144, 92)
LEAD = (69, 69, 66)
IRON = (42, 44, 42)
SKY = (84, 111, 122)
SLATE = (86, 83, 79)
ROOF = (83, 78, 72)
TRIM = "Castle"


class Geometry:
    def __init__(self):
        self.rng = np.random.default_rng(1847)
        self.parts = defaultdict(list)
        self.angles = [0]

    def poly(self, points, color, role=TRIM):
        p = np.array(points, dtype=float)
        for angle, x, y in reversed(self.angles[1:]):
            c, s = np.cos(angle), np.sin(angle)
            p[:, :2] = p[:, :2] @ np.array([[c, s], [-s, c]]) + [x, y]
        for i in range(1, len(p) - 1):
            self.parts[role].append((p[[0, i, i + 1]], color))

    def box(self, x, y, z, w, d, h, color, role=TRIM):
        p = [
            (x + u * w / 2, y + v * d / 2, z + q * h)
            for q in (0, 1)
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        for face in [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ]:
            self.poly([p[k] for k in face], color, role)

    def lathe(self, x, y, profile, color, n=20):
        for a, b in itertools.pairwise(profile):
            for j in range(n):
                self.poly(
                    [
                        (
                            x + r * math.cos(i * math.tau / n),
                            y + r * math.sin(i * math.tau / n),
                            z,
                        )
                        for (r, z), i in ((a, j), (a, j + 1), (b, j + 1), (b, j))
                    ],
                    color,
                )

    def export(self):
        import bpy
        from export import export_piece

        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.unit_settings.system = "METRIC"
        bpy.context.scene.unit_settings.scale_length = 0.01
        ROOT.mkdir(exist_ok=True, parents=True)
        items = []
        for role, parts in self.parts.items():
            xyz, rgb = map(np.array, zip(*parts))
            xyz = (
                xyz @ np.array([[0.99994, -0.0109, 0], [0.0109, 0.99994, 0], [0, 0, 1]])
                + ORIGIN
            )
            srgb = rgb.astype("f") / 255
            rgba = np.ones((len(xyz), 3, 4), dtype="f")
            rgba[:, :, :3] = np.where(
                srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4
            )[:, None, :]
            items.append(
                export_piece(
                    ROOT / f"SM_CF_Union_{role}.fbx", xyz.astype("f"), rgba, role
                )
            )
        (ROOT / "manifest.json").write_text(json.dumps({"files": items}, indent=2))


def sash(m, x, y, z, w, h, head=False):
    b = m.box
    shade = m.rng.choice([0.79, 0.89, 1, 1.06])
    b(x, y + 0.022, z, w, 0.06, h, np.array(SKY) * shade, "glass")
    for side in (-1, 1):
        b(x + side * (w / 2 + 0.064), y + 0.055, z - 0.1, 0.135, 0.145, h + 0.21, PALE)
        b(x + side * (w / 2 - 0.022), y + 0.063, z, 0.054, 0.051, h, PALE)
    b(x, y + 0.108, z - 0.114, w + 0.44, 0.285, 0.114, STONE)
    b(x, y + 0.057, z + h, w + 0.25, 0.145, 0.143, PALE)
    if head:
        for k in range(3):
            b(
                x,
                y + 0.082 + 0.035 * k,
                z + h + 0.14 + k * 0.052,
                w + 0.37 + k * 0.092,
                0.22 + k * 0.082,
                0.056,
                PALE,
            )
    for k in (-1, 1):
        b(x + w * k / 6, y + 0.065, z, 0.026, 0.04, h, PALE)
    for k in (1, 2, 3, 4):
        b(
            x,
            y + 0.068,
            z + k * h / 4 - 0.025,
            w,
            0.055,
            0.069 if k in (2, 4) else 0.026,
            PALE,
        )


def roof(m, x, y, w, d, z, rise):
    ring = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])
    a = ring * [w / 2 + 0.56, d / 2 + 0.56] + [x, y]
    b = ring * [w / 2 - 4.2, d / 2 - 4.2] + [x, y]
    for i in range(4):
        j = (i + 1) % 4
        m.poly(
            [(*a[i], z), (*a[j], z), (*b[j], z + rise), (*b[i], z + rise)],
            SLATE,
            "tile",
        )
    m.box(x, y, z + rise - 0.1, w - 8.4, d - 8.4, 0.1, ROOF, "tile")
    for offset, extra, height, color in [
        (-0.44, 0.15, 0.1, PALE),
        (-0.18, 0.43, 0.12, STONE),
        (-0.06, 0.56, 0.08, LEAD),
    ]:
        m.box(x, y, z + offset, w + extra * 2, d + extra * 2, height, color)
    for axis, length, other in ((0, w, d), (math.pi / 2, d, w)):
        m.angles.append((axis, x, y))
        for u in np.linspace(
            -length / 2 + 0.24, length / 2 - 0.24, round(length / 0.86)
        ):
            for s in [-1, 1]:
                m.box(u, s * (other / 2 + 0.15), z - 0.36, 0.205, 0.36, 0.186, PALE)
        m.angles.pop()


def lantern(m):
    b = m.box
    b(0, 1.65, 11.85, 2.14, 2.14, 0.28, LEAD)
    b(0, 1.65, 12.13, 1.72, 1.72, 1.55, IRON)
    for a in range(4):
        m.angles.append((a * math.pi / 2, 0, 1.65))
        for x in [-0.82, 0, 0.82]:
            b(x, 0.86, 12.15, 0.12, 0.13, 1.55, PALE)
        for j in range(10):
            b(0, 0.869, 12.19 + 0.137 * j, 1.61, 0.088, 0.053, (167, 163, 143))
        m.angles.pop()
    b(0, 1.65, 13.59, 2, 2, 0.16, PALE)
    b(0, 1.65, 13.75, 2.13, 2.13, 0.08, LEAD)
    m.lathe(
        0,
        1.65,
        [
            (1.11, 13.83),
            (0.94, 13.95),
            (0.84, 14.22),
            (0.53, 14.54),
            (0.29, 14.78),
            (0.13, 15.04),
            (0.13, 15.23),
            (0.22, 15.35),
            (0.17, 15.54),
            (0.015, 15.62),
        ],
        (94, 106, 99),
        12,
    )


def entry(m):
    b = m.box
    # Raised centre and rusticated stone arch. Front faces north.
    b(0, 11.41, 0, 9.14, 0.33, 5.47, STONE, "ashlar")
    b(0, 11.612, 0, 2.34, 0.1, 3.05, (43, 35, 30))
    for s in (-1, 1):
        for z in (0.22, 1.47):
            b(0.56 * s, 11.667, z, 0.95, 0.04, 1.11, (80, 65, 50))
            b(0.56 * s, 11.698, z + 0.06, 0.84, 0.038, 0.99, (46, 39, 33))
        b(0.105 * s, 11.775, 1.1, 0.036, 0.08, 0.35, (181, 141, 73))
        for j in range(8):
            b(1.44 * s, 11.654, j * 0.37, 0.553, 0.24, 0.345, STONE)
        sash(m, 3.31 * s, 11.6, 1.33, 0.86, 2.26)
        for x in [2.37, 4.22]:
            b(x * s, 11.79, 0, 0.69, 0.65, 1.24, STONE)
            m.lathe(
                x * s,
                11.8,
                [
                    (0.397, 1.22),
                    (0.397, 1.33),
                    (0.32, 1.37),
                    (0.32, 1.47),
                    (0.27, 1.52),
                    (0.228, 3.89),
                    (0.28, 3.94),
                    (0.28, 4.02),
                    (0.36, 4.12),
                    (0.36, 4.19),
                ],
                PALE,
            )
            b(x * s, 11.8, 4.19, 0.78, 0.78, 0.17, STONE)
        b(3.4 * s, 11.74, 4.37, 2.79, 0.87, 0.6, STONE)
        for k in range(5):
            b(s * (2.33 + 0.519 * k), 12.189, 4.54, 0.18, 0.085, 0.36, PALE)
        b(3.4 * s, 11.78, 4.97, 2.96, 1.12, 0.183, PALE)
        b(3.4 * s, 11.78, 5.15, 2.72, 0.95, 0.63, LEAD)
        m.lathe(
            3.4 * s,
            11.8,
            [
                (0.35, 5.78),
                (0.28, 5.9),
                (0.17, 6),
                (0.31, 6.21),
                (0.36, 6.46),
                (0.265, 6.67),
                (0.33, 6.76),
                (0.09, 6.95),
                (0.02, 7.06),
            ],
            (103, 98, 85),
        )
    for k in range(13):
        a, beta = math.pi * k / 13, math.pi * (k + 1) / 13

        def point(r, t, y):
            return (r * math.cos(t), y, 2.96 + r * math.sin(t))

        m.poly(
            [point(0, 0, 11.67), point(1.18, beta, 11.67), point(1.18, a, 11.67)],
            SKY,
            "glass",
        )
        m.poly(
            [
                point(1.16, a, 11.786),
                point(1.16, beta - 0.013, 11.786),
                point(1.72, beta - 0.013, 11.786),
                point(1.72, a, 11.786),
            ],
            np.array(STONE) + m.rng.uniform(-15, 10),
        )
    for z, w, h in [
        (5, 5.3, 0.42),
        (5.42, 4.6, 0.43),
        (5.85, 3.32, 0.38),
        (6.23, 2.81, 0.11),
    ]:
        b(0, 11.64, z, w, 0.68, h, (93, 87, 75))
    for j in range(3):
        b(0, 11.97 + j * 0.31, -0.14 * j, 2.88, 0.33, 0.13, STONE)


def lettering(
    m,
    text="UNION-CASTLE HOUSE",
    x=5.17,
    y=7.608,
    z=8.32,
    scale=0.045,
    color=(243, 239, 220),
):
    # Simple raised capitals drawn from the street elevation. Read east to west.
    font = {
        "U": "09 02 20 50 72 79",
        "N": "00 09 70 79",
        "I": "30 39",
        "O": "20 50 72 77 59 29 07 02 20",
        "-": "04 74",
        "C": "71 50 20 02 07 29 59 78",
        "A": "00 39 49 70/14 64",
        "S": "01 20 50 72 73 55 25 06 07 29 59 78",
        "T": "09 69/39 30",
        "L": "09 00 70",
        "E": "79 09 00 70/05 55",
        "H": "00 09/70 79/05 75",
        "D": "00 09 49 77 72 40 00",
        "K": "00 09/79 04/25 70",
        "G": "78 59 29 07 02 20 50 72 74 44",
        "4": "50 59 03 73",
        "W": "09 10 35 60 79",
        "Q": "20 50 72 77 59 29 07 02 20/32 70",
        "Y": "09 35 69/35 30",
        " ": "",
    }
    for i, c in enumerate(text):
        for path in font[c].split("/"):
            pts = [
                np.array([x - scale * (13.1 * i + int(k[0])), z + int(k[1]) * scale])
                for k in path.split()
            ]
            for p, q in itertools.pairwise(pts):
                v = q - p
                n = np.array([-v[1], v[0]]) * (0.67 * scale) / np.linalg.norm(v)
                m.poly(
                    [(a, y, h) for a, h in [p + n, q + n, q - n, p - n]],
                    color,
                )


def forecourt(m):
    """Canute Road street furniture. Local coordinates in the building frame."""
    b = m.box

    def pole(x, y, z, h, r=0.063):
        m.lathe(
            x,
            y,
            [
                (r * 1.44, z - 0.14),
                (r * 1.44, z + 0.31),
                (r, z + 0.38),
                (r, h),
                (r * 0.04, h + 0.035),
            ],
            IRON,
            12,
        )

    # Edged planting strip with regular wrought iron hoops along the pavement.
    b(8.62, 14.10, -0.25, 11.76, 1.72, 0.25, (71, 57, 41))
    for y in (13.28, 14.93):
        b(8.62, y, -0.26, 11.96, 0.12, 0.33, (128, 117, 99))
    for x in (2.7, 14.54):
        b(x, 14.1, -0.25, 0.12, 1.74, 0.31, (122, 117, 101))
    for x in np.arange(2.77, 14.58, 0.23):
        b(x, 14.94, 0.045, 0.023, 0.023, 0.68, IRON)
    for h in (0.2, 0.72):
        b(8.62, 14.94, h, 11.95, 0.03, 0.034, IRON)
    for s in (-1, 1):
        for i in range(4):
            x = s * (2.17 + i * 2.15)
            pole(x, 16.27, -0.19, 0.64, 0.073)
            b(x, 16.27, 0.44, 0.16, 0.16, 0.065, (184, 165, 84))

    # Crossings at the Platform Road and Terminus Terrace junction.
    def disk(x, y, z, r, col):
        for k in range(24):
            m.poly(
                [(x, y, z)]
                + [
                    (
                        x + r * math.cos(-i * math.tau / 24),
                        y,
                        z + r * math.sin(-i * math.tau / 24),
                    )
                    for i in (k, k + 1)
                ],
                col,
            )

    def signal(x, y, z, yaw):
        m.angles.append((math.radians(yaw), x, y))
        pole(0, 0, z, z + 3.62)
        b(0, 0.15, z + 2.2, 0.50, 0.14, 1.30, (191, 191, 173))
        b(0, 0.24, z + 2.238, 0.45, 0.14, 1.23, (28, 32, 33))
        for i, col in enumerate([(23, 80, 64), (65, 49, 26), (237, 45, 24)]):
            h = z + 2.455 + i * 0.395
            disk(0, 0.32, h, 0.144, (13, 14, 16))
            disk(0, 0.33, h, 0.118, col)
            for k in range(10):

                def v(j, d, h=h):
                    t = j * math.pi / 10
                    return (0.155 * math.cos(t), d, h + 0.155 * math.sin(t))

                m.poly([v(k, 0.32), v(k + 1, 0.32), v(k + 1, 0.51), v(k, 0.51)], IRON)
        b(0.085, 0.07, z + 1.08, 0.19, 0.18, 0.27, (227, 173, 34))
        b(0.085, 0.17, z + 1.11, 0.142, 0.017, 0.22, IRON)
        m.angles.pop()

    signal(-6.75, 20.62, -0.31, -74)
    signal(-7.45, 36.62, -0.73, 102)
    signal(15.05, 44.58, -0.94, -6)
    signal(24.86, 19.5, -0.27, 2)
    # Fingerboards seen in Geograph 2775012. Simplified text and arrows.
    m.angles.append((-0.18, 18.06, 17.55))
    for x in (-0.9, 0.9):
        pole(x, 0, -0.14, 3.5, 0.042)
    for h, label, start in [(2.91, "DOCKS GATE 4", 1.17), (2.36, "WESTQUAY", 0.86)]:
        b(0, 0.075, h, 2.91, 0.084, 0.505, IRON)
        b(0, 0.127, h + 0.031, 2.84, 0.035, 0.443, PALE)
        lettering(m, label, start, 0.155, h + 0.188, 0.015, IRON)
        m.poly(
            [(-1.26, 0.16, h + 0.26), (-0.99, 0.16, h + 0.41), (-0.99, 0.16, h + 0.11)],
            IRON,
        )
    m.angles.pop()
    for x, y, z in [(-7.3, 28.81, -0.35), (1.32, 33.97, -0.42)]:
        b(x, y, z - 0.23, 0.77, 0.77, 0.23, LEAD)
        b(x, y, z, 0.4, 0.28, 1.02, (237, 177, 28))
        b(x, y + 0.145, z + 0.24, 0.34, 0.018, 0.69, PALE)
        disk(x, y + 0.16, z + 0.68, 0.145, (34, 77, 131))
        m.poly(
            [
                (x - 0.068, y + 0.17, z + 0.75),
                (x + 0.072, y + 0.17, z + 0.63),
                (x - 0.06, y + 0.17, z + 0.59),
            ],
            PALE,
        )
    # Stand-off pedestrian railing around the splitter, open at the crossing.
    m.angles.append((0.18, -12.2, 27.04))
    for h in (-0.31, 0.54):
        b(0, 0, h, 7.8, 0.044, 0.045, IRON)
    for i, x in enumerate(np.linspace(-3.9, 3.9, 53)):
        w = 0.057 if i % 13 == 0 else 0.019
        b(x, 0, -0.72 if w > 0.05 else -0.32, w, w, 1.3 if w > 0.05 else 0.88, IRON)
    m.angles.pop()
    for x, y, z in [(-15.6, 18.4, -0.28), (15.9, 18.65, -0.16)]:
        pole(x, y, z, 7.35, 0.072)
        b(x, y + 0.52, 7.29, 0.092, 1.14, 0.08, IRON)
        b(x, y + 1.14, 7.19, 0.32, 0.76, 0.13, LEAD)
        b(x, y + 1.14, 7.15, 0.27, 0.62, 0.049, PALE)


def build():
    m = Geometry()
    b = m.box
    b(0, -1.8, 0, 19.48, 18.7, 10.09, BRICK, "buff")
    roof(m, 0, -1.8, 19.48, 18.7, 10.1, 1.8)
    for x in np.linspace(-6.44, 6.44, 5):
        sash(m, x, 7.55, 5.53, 1.41, 2.13, True)
        for z in (1.05, 5.63):
            m.angles.append((math.pi, 0, 0))
            sash(m, x, 11.15, z, 1.45, 2.22)
            m.angles.pop()
    lettering(m)
    lantern(m)
    for side in (-1, 1):
        x = 14.48 * side
        b(x, -1.655, 0, 9.5, 13.27, 8.39, BRICK, "buff")
        roof(m, x, -1.655, 9.5, 13.27, 8.4, 1.2)
        for dx in (-2.94, 0, 2.94):
            sash(m, x + dx, 4.98, 5.13, 1.35, 2)
            m.angles.append((math.pi, x, -8.29))
            for z in (1.12, 5.09):
                sash(m, dx, 0, z, 1.34, 2.04)
            m.angles.pop()
        # End return.
        m.angles.append((-side * math.pi / 2, 19.23 * side, -1.655))
        for dx in (-4.86, -1.62, 1.62, 4.86):
            for z in (1.08, 5.13):
                sash(m, dx, 0, z, 1.32, 2.15)
        m.angles.pop()
        for x, y, z in [
            (side * 16.68, -2, 9.28),
            (side * 8.1, 1.3, 11.3),
            (side * 4.1, -5.2, 11.75),
        ]:
            b(x, y, z, 0.84, 0.89, 1.49, BRICK, "buff")
            b(x, y, z + 1.4, 1.12, 1.14, 0.14, LEAD)
            for dx in (-0.23, 0.23):
                m.lathe(
                    x + dx,
                    y,
                    [
                        (0.15, z + 1.54),
                        (0.135, z + 1.91),
                        (0.17, z + 1.93),
                        (0.17, z + 2),
                    ],
                    (130, 80, 54),
                )
        for k in range(10):
            b(
                side * 9.38,
                7.55,
                5.01 + k * 0.439,
                0.69,
                0.205,
                0.42,
                (160, 128, 83),
                "buff",
            )
        # The single-storey extension has shallow end bays.
        for x, w, y in [(6.29, 12.58, 11.32), (15.74, 6.32, 9.53)]:
            x *= side
            b(x, (y + 4.59) / 2, -0.54, w, y - 4.59, 5.43, STONE, "ashlar")
            for z, h, d, color in [
                (-0.32, 0.59, 0.12, LEAD),
                (0.27, 0.13, 0.155, STONE),
                (4.34, 0.15, 0.17, PALE),
                (4.83, 0.21, 0.26, LEAD),
            ]:
                b(x, y + d / 2, z, w, d, h, color)
            for z in [5.1, 5.79]:
                b(x, y, z, w, 0.064, 0.058, IRON)
            for dx in np.arange(-w / 2 + 0.07, w / 2, 0.17):
                b(x + dx, y, 4.88, 0.021, 0.022, 0.937, IRON)
            for j in range(10):
                b(
                    x + side * (w / 2 - 0.307),
                    y + 0.026,
                    0.47 + 0.39 * j,
                    0.614,
                    0.14,
                    0.366,
                    PALE,
                )
        for x in [6.48, 10.76, 14.3, 17.1]:
            sash(m, x * side, 11.32 if x < 12 else 9.53, 0.95, 1.22, 2.63)
        b(side * 12.6, 10.42, 4.87, 0.18, 1.86, 0.18, LEAD)
        b(side * 18.98, 7.18, 4.86, 0.17, 4.76, 0.17, LEAD)
        for x, y, d in [(12.6, 10.42, 1.86), (18.98, 7.18, 4.76)]:
            b(side * x, y, 5.79, 0.06, d, 0.06, IRON)
            for dy in np.arange(-d / 2, d / 2, 0.17):
                b(side * x, y + dy, 4.92, 0.024, 0.024, 0.91, IRON)
    entry(m)
    forecourt(m)
    return m


if __name__ == "__main__":
    build().export()
