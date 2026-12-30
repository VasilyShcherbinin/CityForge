"""Build an original UK sports hatch and four wheel pivots.

Run with the same bpy Python environment used for street_export.py. Model
coordinates are metres (+X forward, +Y left, +Z up). Unreal offsets stored in
the manifest are centimetres, already reflected to +Y right.
"""

import itertools
import json
from collections import defaultdict
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from street_cars import BLACK, CHROME, WHITE, make_car

OUT = Path(__file__).resolve().parents[2] / "unreal/CityForge/Saved/DriveCar"
WHEELS = {
    "FL": (128, -75.6, 30.6),
    "FR": (128, 75.6, 30.6),
    "RL": (-128, -75.6, 30.6),
    "RR": (-128, 75.6, 30.6),
}
PAINT = (194, 23, 30)
CARBON = (36, 39, 43)
BRAKE = (245, 19, 13)
DARK = (13, 16, 20)


class Trim:
    """Small hard-surface details, all per-face colours in sRGB."""

    def __init__(self):
        self.triangles = defaultdict(list)
        self.colors = defaultdict(list)

    def face(self, role, color, *points):
        for i in range(1, len(points) - 1):
            self.triangles[role].append([points[0], points[i], points[i + 1]])
            self.colors[role].append(color)

    def join(self, role, color, a, b):
        for i in range(len(a)):
            self.face(role, color, a[i - 1], a[i], b[i], b[i - 1])

    def tube(self, role, color, start, stop, radius, end_radius=None, facets=10):
        """Taper a circular section along a vector and cap both ends."""
        v = np.subtract(stop, start)
        v /= np.linalg.norm(v)
        normal = np.cross(v, np.eye(3)[np.argmin(abs(v))])
        normal /= np.linalg.norm(normal)
        theta = np.arange(facets)[:, None] * (2 * pi / facets)
        ring = np.cos(theta) * normal + np.sin(theta) * np.cross(v, normal)
        a = start + radius * ring
        b = stop + (radius if end_radius is None else end_radius) * ring
        self.join(role, color, a, b)
        self.face(role, color, *a[::-1])
        self.face(role, color, *b)

    def block(self, role, color, center, size):
        x, y, z = center
        u, v, w = np.array(size) * 0.5
        a = np.array(
            [
                [x - u, y - v, z - w],
                [x + u, y - v, z - w],
                [x + u, y + v, z - w],
                [x - u, y + v, z - w],
            ]
        )
        b = a + (0, 0, 2 * w)
        self.join(role, color, a, b)
        self.face(role, color, *a[::-1])
        self.face(role, color, *b)

    def apply(self, parts):
        for role, faces in self.triangles.items():
            old, rgb = parts[role]
            parts[role] = (
                np.concatenate((old, faces)),
                np.concatenate((rgb, np.array(self.colors[role], dtype=np.uint8))),
            )


def registration(trim):
    # Fictional UK-format registration. Glyphs are original five-by-seven masks.
    letters = {
        "C": [14, 17, 16, 16, 16, 17, 14],
        "F": [31, 16, 16, 30, 16, 16, 16],
        "2": [14, 17, 1, 2, 4, 8, 31],
        "6": [14, 16, 16, 30, 17, 17, 14],
        "G": [14, 17, 16, 23, 17, 17, 15],
        "T": [31, 4, 4, 4, 4, 4, 4],
        "S": [15, 16, 16, 14, 1, 1, 30],
    }
    for sign in (-1, 1):
        z = 0.637 * 1.48 + 0.016 - 0.052 * sign - 0.061 - 0.313
        for i, letter in enumerate("CF26GTS"):
            y = sign * ((i - 3) * 0.062 + (0.015 if i >= 4 else -0.015))
            for j, row in enumerate(letters[letter]):
                for k in range(5):
                    if row & (16 >> k):
                        trim.block(
                            "rubber",
                            DARK,
                            (
                                sign * 2.0615,
                                y + sign * (k - 2) * 0.009,
                                z + (3 - j) * 0.010,
                            ),
                            (0.003, 0.0091, 0.0101),
                        )
        for side in (-1, 1):
            trim.tube(
                "metal",
                CARBON,
                (sign * 2.060, side * 0.240, z),
                (sign * 2.065, side * 0.240, z),
                0.0055,
            )


def tailgate(trim):
    # Raked roof extension with return lip, underside and integrated brake lamp.
    def section(y):
        dz = -0.072 * y * y
        return [
            (x + 0.08 * y * y, y, z + dz)
            for x, z in (
                (-1.38, 1.428),
                (-1.41, 1.469),
                (-1.52, 1.483),
                (-1.69, 1.478),
                (-1.72, 1.464),
                (-1.72, 1.437),
                (-1.67, 1.425),
                (-1.48, 1.414),
            )
        ]

    rows = [section(y) for y in np.linspace(-0.675, 0.675, 25)]
    for a, b in itertools.pairwise(rows):
        for i in range(len(a)):
            trim.face(
                "body" if i in [1, 2, 3, 4] else "rubber",
                PAINT if i in [1, 2, 3, 4] else CARBON,
                a[i],
                a[i - 1],
                b[i - 1],
                b[i],
            )
    trim.face("body", PAINT, *rows[0])
    trim.face("body", PAINT, *rows[-1][::-1])
    trim.block("rubber", DARK, (-1.712, 0, 1.444), (0.025, 0.42, 0.036))
    for y in np.linspace(-0.18, 0.18, 18):
        trim.block("light", BRAKE, (-1.726, y, 1.445), (0.007, 0.018, 0.015))
    # Heat strips follow rear screen crown. A low central wiper rests to the left.
    for t in np.linspace(0.18, 0.86, 8):
        x = -1.712 + 0.228 * t - 0.003
        z = 1.039 * (1 - t) + 1.378 * t
        pts = [
            (x, u * (0.80 - 0.13 * t), z + 0.053 * (1 - u * u))
            for u in np.linspace(-0.814, 0.814, 21)
        ]
        for p, q in itertools.pairwise(pts):
            trim.face(
                "rubber",
                (40, 37, 36),
                q,
                p,
                np.add(p, [0, 0, 0.002]),
                np.add(q, [0, 0, 0.002]),
            )
    trim.tube("rubber", BLACK, (-1.74, 0, 1.073), (-1.785, 0, 1.101), 0.035, 0.021)
    trim.tube("rubber", BLACK, (-1.783, 0, 1.1), (-1.739, 0.312, 1.138), 0.014, 0.010)
    trim.tube("rubber", BLACK, (-1.733, 0.093, 1.148), (-1.739, 0.53, 1.12), 0.009)
    # Short swept shark-fin antenna.
    a = [(-1.23, -0.018, 1.458), (-1.206, -0.010, 1.544), (-1.043, -0.019, 1.471)]
    b = [(x, -y, z) for x, y, z in a]
    trim.join("rubber", CARBON, a, b)
    trim.face("rubber", CARBON, *a[::-1])
    trim.face("rubber", CARBON, *b)
    # Licence recess, rear camera, number plate lights and steel load guard.
    trim.block("rubber", CARBON, (-2.030, 0, 0.634), (0.022, 0.591, 0.159))
    trim.block("body", PAINT, (-2.040, 0, 0.720), (0.060, 0.596, 0.021))
    trim.tube("rubber", DARK, (-2.047, 0, 0.712), (-2.077, 0, 0.712), 0.017, 0.012)
    trim.tube("window", (67, 90, 111), (-2.074, 0, 0.712), (-2.079, 0, 0.712), 0.007)
    for side in (-1, 1):
        trim.block("light", WHITE, (-2.057, side * 0.171, 0.708), (0.013, 0.054, 0.006))
    trim.block("rubber", CARBON, (-2.028, 0, 0.455), (0.013, 1.129, 0.012))
    trim.block("metal", (110, 120, 123), (-2.031, 0, 0.437), (0.023, 1.009, 0.016))


def coachwork(trim):
    for side in (-1, 1):
        # Seal the backs of the wheel wells, so no daylight is visible above tyres.
        for x in (-1.28, 1.28):
            lip = [
                (x + 0.363 * cos(t), side * 0.575, 0.306 + 0.363 * sin(t))
                for t in np.linspace(0, pi, 25)
            ]
            trim.face("rubber", DARK, *(lip if side < 0 else lip[::-1]))
        # Mirror lens sits outside the rounded housing, facing back down the road.
        trim.tube(
            "window",
            (111, 138, 155),
            (0.797, side * 0.962, 1.037),
            (0.772, side * 0.962, 1.037),
            0.056,
            0.049,
            24,
        )
        # Black seals follow the pressings of the door skin from sill to glass.
        for x in (-0.268, 0.833):
            belt = 0.637 * 1.48 + 0.016 - 0.052 * x / 1.87 - 0.061 * (x / 1.87) ** 4
            points = [
                (
                    x,
                    side * (0.885 + dy - 0.058 * (x / 1.87) ** 6),
                    0.155 + t * (belt - 0.155),
                )
                for t, dy in (
                    (0.14, -0.009),
                    (0.32, -0.014),
                    (0.68, -0.001),
                    (0.74, 0.004),
                    (0.763, -0.002),
                    (0.925, -0.007),
                    (1, -0.039),
                )
            ]
            for p, q in itertools.pairwise(points):
                trim.tube("rubber", BLACK, p, q, 0.003, facets=6)
        trim.tube(
            "metal",
            (89, 97, 106),
            (-0.812, side * 0.879, 0.238),
            (0.789, side * 0.879, 0.238),
            0.006,
        )

    # Tinted panoramic roof shaped to the same five longitudinal crown rows.
    def strip(x, z, w, t):
        return (x, t * w, z + 0.053 * (1 - t * t) + 0.005)

    crown = [(-1.011, 1.423, 0.671), (-0.55, 1.427, 0.678), (0.164, 1.420, 0.678)]
    for a, b in itertools.pairwise(crown):
        for t in np.arange(-0.75, 0.75, 0.125):
            trim.face(
                "window",
                (26, 34, 38),
                strip(*a, t),
                strip(*b, t),
                strip(*b, t + 0.125),
                strip(*a, t + 0.125),
            )


def fascia(trim):
    # Painted-in light bridge and layered running lamps with segmented reflectors.
    trim.block("rubber", DARK, (-2.029, 0, 0.820), (0.026, 0.785, 0.114))
    trim.block("light", (149, 10, 13), (-2.044, 0, 0.826), (0.009, 0.79, 0.018))
    for side in (-1, 1):

        def point(u, z, depth=0, side=side):
            return -2.056 + 0.155 * u**6 - depth, side * u * 0.817, z + 0.083 * u

        for u in np.linspace(0.485, 0.902, 19):
            a, b = (u - 0.009, u + 0.009) if side > 0 else (u + 0.009, u - 0.009)
            trim.face(
                "light",
                BRAKE,
                point(b, 0.795),
                point(a, 0.795),
                point(a, 0.821),
                point(b, 0.821),
            )
        for u in np.linspace(0.492, 0.889, 8):
            a, b = (u - 0.017, u + 0.017) if side > 0 else (u + 0.017, u - 0.017)
            trim.face(
                "light",
                (224, 133, 31),
                point(b, 0.77),
                point(a, 0.77),
                point(a, 0.781),
                point(b, 0.781),
            )
        trim.block("light", WHITE, (-2.052, side * 0.397, 0.789), (0.008, 0.041, 0.012))
        # Rolled stainless exhaust tips with dark recessed bores.
        y = side * 0.50
        trim.tube(
            "metal",
            (96, 101, 109),
            (-1.896, y, 0.223),
            (-2.081, y, 0.223),
            0.049,
            0.066,
            32,
        )
        trim.tube(
            "metal", CHROME, (-2.078, y, 0.223), (-2.097, y, 0.223), 0.066, 0.067, 32
        )
        trim.tube(
            "rubber",
            (5, 7, 9),
            (-2.097, y, 0.223),
            (-2.098, y, 0.223),
            0.059,
            0.059,
            32,
        )
        # Sport skirts, front splitter, thin pinstripe, small side repeaters.
        trim.block("rubber", CARBON, (0, side * 0.857, 0.146), (1.789, 0.083, 0.044))
        trim.block("body", PAINT, (0, side * 0.901, 0.146), (1.704, 0.007, 0.010))
        trim.block(
            "light", (255, 146, 27), (0.871, side * 0.885, 0.743), (0.094, 0.013, 0.021)
        )
    trim.block("rubber", CARBON, (-1.973, 0, 0.208), (0.145, 1.38, 0.147))
    trim.block("metal", (91, 96, 101), (-2.048, 0, 0.281), (0.012, 1.296, 0.008))
    for y in np.linspace(-0.345, 0.345, 7):
        trim.block("rubber", DARK, (-2.029, y, 0.190), (0.098, 0.017, 0.127))
    trim.block("rubber", CARBON, (1.955, 0, 0.155), (0.181, 1.365, 0.042))
    for x in (-2.046, 2.048):
        direction = np.sign(x)
        z = 0.821 if x < 0 else 0.714
        trim.tube(
            "metal",
            CHROME,
            (x - 0.026 * direction, 0, z),
            (x + 0.009 * direction, 0, z),
            0.057,
            0.057,
            32,
        )
        trim.tube(
            "rubber",
            DARK,
            (x + 0.009 * direction, 0, z),
            (x + 0.012 * direction, 0, z),
            0.050,
            0.050,
            32,
        )
        for side in (-1, 1):
            trim.tube(
                "metal",
                CHROME,
                (x + 0.014 * direction, side * 0.038, z + 0.018),
                (x + 0.014 * direction, 0, z - 0.019),
                0.007,
                0.009,
            )


def drive_parts():
    parts = make_car(0, split_wheels=True)
    body = parts["Chassis"]
    body["body"][1][:] = PAINT
    trim = Trim()
    registration(trim)
    tailgate(trim)
    fascia(trim)
    coachwork(trim)
    trim.apply(body)
    for group, offset in WHEELS.items():
        center = np.array(offset) * [0.01, -0.01, 0.01]
        wheel = parts[group]
        for xyz, rgb in wheel.values():
            xyz -= center
        # Rim buttons and tread wear grooves are attached to the rotating wheel.
        side = 1 if group.endswith("L") else -1
        trim = Trim()
        trim.tube(
            "metal",
            CARBON,
            (0, side * 0.117, 0),
            (0, side * 0.124, 0),
            0.028,
            0.028,
            24,
        )
        for j in range(32):
            a = 2 * pi * j / 32
            trim.tube(
                "rubber",
                BLACK,
                (0.3035 * cos(a), -0.047, 0.3035 * sin(a)),
                (0.3035 * cos(a), 0.047, 0.3035 * sin(a)),
                0.0025,
                facets=6,
            )
        trim.apply(wheel)
    return parts


def main():
    import bpy
    from export import export_piece

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(parents=True, exist_ok=True)
    files = []
    for group, parts in drive_parts().items():
        for role, (xyz, colors) in parts.items():
            assert np.isfinite(xyz).all() and len(colors) == len(xyz)
            srgb = colors.astype("f") / 255
            linear = np.where(
                srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4
            )
            rgba = np.ones((len(xyz), 3, 4), dtype="f")
            rgba[:, :, :3] = linear[:, None, :]
            path = OUT / f"SM_Drive_{group}_{role}.fbx"
            item = export_piece(path, xyz.astype("f"), rgba, role)
            files.append(dict(item, group=group))
    manifest = {"files": files, "wheel_centres_cm": WHEELS, "wheel_radius_cm": 30.6}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        "Drive car:",
        len(files),
        "meshes,",
        sum(f["triangles"] for f in files),
        "triangles",
    )


if __name__ == "__main__":
    main()
