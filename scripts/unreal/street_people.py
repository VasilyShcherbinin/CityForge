"""Original adult street extras, for mid-distance views. No external assets.

Geometry is right handed (X forward, Y left, Z up) in metres, with one sRGB
colour per face. Outfits and poses are illustrative, independent of the survey.
"""

import numpy as np

# Height, breadth, shoulder cut, stride half-length, head turn, jacket, trousers,
# skin, hair, shoes, trim, wardrobe.
_LOOKS = [
    (
        1.81,
        1.03,
        0,
        0.246,
        12,
        "2d4859",
        "3e4244",
        "ba815c",
        "352921",
        "47352e",
        "be9a69",
        "pack",
    ),
    (
        1.65,
        0.94,
        1,
        -0.18,
        -22,
        "bf6943",
        "384861",
        "dba686",
        "5b3426",
        "372f2c",
        "e2cfa7",
        "coat",
    ),
    (
        1.76,
        1.13,
        0,
        0.022,
        35,
        "496254",
        "a4997d",
        "75452f",
        "261f1b",
        "342e2b",
        "9e693b",
        "bag",
    ),
    (
        1.69,
        1.02,
        1,
        0.156,
        -8,
        "335b68",
        "355965",
        "935337",
        "221e1e",
        "814432",
        "ca9849",
        "dress",
    ),
    (
        1.87,
        0.99,
        0,
        -0.22,
        -12,
        "a8a89d",
        "303643",
        "d9a184",
        "42312c",
        "372e2a",
        "494842",
        "coat",
    ),
    (
        1.63,
        0.97,
        1,
        -0.03,
        27,
        "92859a",
        "32353c",
        "c68d62",
        "262325",
        "dad4c6",
        "4b3930",
        "bag",
    ),
    (
        1.78,
        1.11,
        0,
        0.195,
        -15,
        "904639",
        "384f66",
        "e5b095",
        "827568",
        "282c31",
        "d4cdc0",
        "sweater",
    ),
    (
        1.72,
        0.93,
        1,
        0.231,
        17,
        "c8a047",
        "343039",
        "e3ad8a",
        "c19763",
        "695346",
        "374955",
        "pack",
    ),
    (
        1.74,
        1.01,
        0,
        -0.143,
        4,
        "ded7c8",
        "5b6350",
        "a66a43",
        "302724",
        "a09a8e",
        "274556",
        "tee",
    ),
    (
        1.68,
        1.04,
        1,
        -0.185,
        11,
        "314056",
        "66615f",
        "e0b49b",
        "7d6453",
        "2e2722",
        "ab6247",
        "scarf",
    ),
]


def _colour(s):
    return np.frombuffer(bytes.fromhex(s), np.uint8).astype(float)


class _Mesh:
    def __init__(self):
        self.tri = []
        self.rgb = []

    def loft(self, rings, colour):
        """Join CCW cross sections, including end caps."""
        rings = np.asarray(rings)
        lower, upper = rings[:-1], rings[1:]
        right = np.roll(rings, -1, axis=1)
        faces = [
            np.stack((lower, right[:-1], upper), 2).reshape(-1, 3, 3),
            np.stack((right[:-1], right[1:], upper), 2).reshape(-1, 3, 3),
        ]
        for i, flip in ((0, -1), (-1, 1)):
            ends = rings[i, ::flip]
            faces.append(
                np.stack(
                    (
                        np.broadcast_to(ends.mean(0), ends.shape),
                        ends,
                        np.roll(ends, -1, axis=0),
                    ),
                    1,
                )
            )
        tri = np.concatenate(faces)
        self.tri.append(tri)
        self.rgb.append(np.broadcast_to(colour, (len(tri), 3)))

    @staticmethod
    def rings(rows, n, power):
        # z, x, y, forward radius, lateral radius
        z, x, y, a, b = np.array(rows).T[:, :, None]
        t = np.arange(n) * 2 * np.pi / n
        u, v = np.cos(t), np.sin(t)
        return np.stack(
            np.broadcast_arrays(
                x + a * np.sign(u) * abs(u) ** power,
                y + b * np.sign(v) * abs(v) ** power,
                z,
            ),
            2,
        )

    def profile(self, rows, colour, n=14, power=1):
        self.loft(self.rings(rows, n, power), colour)

    def oval(self, xyz, radii, colour, n=10, steps=6):
        x, y, z = xyz
        a, b, c = radii
        self.profile(
            [
                (z + c * np.sin(t), x, y, a * np.cos(t), b * np.cos(t))
                for t in np.linspace(-1.4, 1.4, steps)
            ],
            colour,
            n,
        )

    def cord(self, points, radius, colour, n=7):
        p = np.array(points)
        axis = np.gradient(p, axis=0)
        axis /= np.linalg.norm(axis, axis=1, keepdims=True)
        ref = np.eye(3)[np.argmin(np.abs(axis).max(0))]
        u = np.cross(axis, ref)
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        v = np.cross(axis, u)
        t = np.arange(n)[:, None] * 2 * np.pi / n
        self.loft(
            [o + radius * (a * np.cos(t) + b * np.sin(t)) for o, a, b in zip(p, u, v)],
            colour,
        )


def _head(m, index, skin, hair, turn, slim, trim):
    start = len(m.tri)
    face = [
        (1.516, 0.058, 0.025, 0.031),
        (1.529, 0.043, 0.052, 0.049),
        (1.552, 0.025, 0.068, 0.063),
        (1.575, 0.008, 0.088, 0.072),
        (1.602, -0.001, 0.102, 0.079),
        (1.621, -0.006, 0.103, 0.079),
        (1.638, -0.007, 0.108, 0.080),
        (1.669, -0.009, 0.106, 0.081),
        (1.703, -0.015, 0.091, 0.072),
        (1.727, -0.016, 0.061, 0.051),
        (1.737, -0.013, 0.031, 0.027),
    ]
    m.profile([(z, x, 0, a, b * (1 - 0.05 * slim)) for z, x, a, b in face], skin, 18)
    m.profile(
        [
            (1.579, 0.096, 0, 0.006, 0.011),
            (1.589, 0.105, 0, 0.014, 0.016),
            (1.596, 0.107, 0, 0.015, 0.012),
            (1.631, 0.097, 0, 0.005, 0.007),
        ],
        skin * 0.97,
        10,
    )
    m.oval((0.094, 0, 1.561), (0.004, 0.022, 0.004), skin * [0.88, 0.68, 0.73], 10, 4)
    for side in [-1, 1]:
        m.oval((0.003, 0.077 * side, 1.598), (0.016, 0.011, 0.03), skin * 0.97)
        m.oval((0.090, 0.031 * side, 1.613), (0.004, 0.012, 0.0038), hair * 0.58, 8, 4)
        m.cord(
            [
                (0.1, side * 0.013, 1.628),
                (0.094, side * 0.036, 1.631),
                (0.08, side * 0.052, 1.626),
            ],
            0.0035,
            hair,
            5,
        )
        if index in (2, 6):
            m.oval((0.1, 0.033 * side, 1.613), (0.006, 0.030, 0.017), _colour("393639"))
            m.cord(
                [(0.1, side * 0.051, 1.619), (0.007, side * 0.079, 1.617)], 0.003, hair
            )
    if index in (2, 6):
        m.cord([(0.103, -0.01, 1.618), (0.103, 0.01, 1.618)], 0.003, hair)
    if index in (0, 4):
        m.profile(
            [
                (1.505, 0.052, 0, 0.028, 0.032),
                (1.53, 0.045, 0, 0.057, 0.056),
                (1.551, 0.02, 0, 0.078, 0.068),
                (1.563, 0.013, 0, 0.073, 0.071),
            ],
            hair * 0.93,
        )
    # Raise the hairline over the forehead and taper the nape behind the ears.
    angles = np.arange(22) * 2 * np.pi / 22
    cap = []
    for t in [0, 0.24, 0.49, 0.7, 0.88, 0.98]:
        line = 0.48 - 0.86 * np.cos(angles) + 0.07 * np.sin(angles * 3 + index)
        lat = line * (1 - t) - np.pi / 2 * t
        r = np.cos(lat) * (1 + 0.032 * np.cos(angles * 7 + index))
        cap.append(
            np.stack(
                (
                    -0.011 + 0.122 * r * np.cos(angles),
                    0.093 * r * np.sin(angles),
                    1.641 - 0.111 * np.sin(lat),
                ),
                1,
            )
        )
    m.loft(cap, hair)
    if index in (1, 7, 9):
        m.profile(
            [
                (1.4, -0.132, 0.014, 0.035, 0.083),
                (1.46, -0.111, 0, 0.05, 0.111),
                (1.55, -0.084, 0, 0.067, 0.102),
                (1.64, -0.067, 0, 0.067, 0.086),
            ],
            hair,
            18,
            0.78,
        )
    if index in (3, 5):
        m.oval((-0.103, 0, 1.703), (0.064, 0.063, 0.066), hair * 1.05, 14, 8)
    if index == 8:
        m.oval((-0.009, 0, 1.69), (0.125, 0.101, 0.084), trim, 16, 8)
        m.oval((0.108, 0, 1.663), (0.076, 0.088, 0.009), trim * 0.9, 16, 5)
    a = np.radians(turn)
    c, s = np.cos(a), np.sin(a)
    for tri in m.tri[start:]:
        tri[:] = tri @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [0.029, 0, 0]


def _leg(m, side, stride, slim, pants, skin, shoe, dress):
    step = side * stride
    y = side * (0.09 - min(abs(stride) * 0.16, 0.038))
    spread = 0.085 * side
    lift = max(0, -step) * 0.21
    # Roll the trailing foot forwards about its toe.
    pivot = len(m.tri)
    m.profile(
        [
            (0, 0.06, 0, 0.141, 0.048),
            (0.009, 0.06, 0, 0.144, 0.052),
            (0.029, 0.06, 0, 0.142, 0.052),
        ],
        _colour("a9a395") if slim else shoe * 0.64,
        16,
        0.72,
    )
    m.profile(
        [
            (0.025, 0.06, 0, 0.141, 0.052),
            (0.054, 0.058, 0, 0.14, 0.051),
            (0.069, 0.047, 0, 0.126, 0.049),
            (0.085, 0.016, 0, 0.091, 0.047),
            (0.112, 0.001, 0, 0.067, 0.047),
            (0.123, -0.005, 0, 0.056, 0.044),
        ],
        shoe,
        16,
        0.83,
    )
    for z in [0.077, 0.086, 0.095]:
        x = 0.138 - (z - 0.077) * 2.4
        m.cord(
            [
                (x - 0.018, -0.035, z - 0.005),
                (x, 0, z + 0.004),
                (x - 0.018, 0.035, z - 0.005),
            ],
            0.0025,
            shoe * 1.28,
            5,
        )
    a = lift / 0.204
    c, s = np.cos(a), np.sin(a)
    for tri in m.tri[pivot:]:
        tri[:] = (tri - [0.2, 0, 0]) @ [[c, 0, -s], [0, 1, 0], [s, 0, c]] + [
            step + 0.2,
            y,
            0,
        ]
    ankle = step + 0.09 * s
    k = step * 0.44 + 0.028 + lift * 1.75
    knee = 0.498 + lift * 0.68
    rows = [
        (0.083 + lift, ankle, y, 0.045, 0.037),
        (0.16 + lift, ankle, y, 0.045, 0.037),
        (0.228 + lift, 0.68 * ankle + 0.32 * k - 0.014, y, 0.047, 0.04),
        (0.333 + lift, 0.42 * ankle + 0.58 * k - 0.025, y, 0.063, 0.052),
        (knee - 0.067, k - 0.025, 0.5 * (y + spread), 0.054, 0.047),
        (knee, k, 0.5 * (y + spread), 0.064, 0.052),
        (knee + 0.058, k * 0.88, spread, 0.062, 0.058),
        (0.708, 0.56 * k, spread, 0.087, 0.073),
        (0.822, 0.22 * k - 0.01, spread, 0.096, 0.083),
        (0.903, -0.017, spread, 0.105, 0.09),
        (0.966, -0.018, spread, 0.098, 0.081),
    ]
    if dress:
        m.profile(rows, skin)
    else:
        m.profile([(z, x, cy, a + 0.012, b + 0.012) for z, x, cy, a, b in rows], pants)
        m.profile(
            [
                (0.089 + lift, ankle, y, 0.059, 0.054),
                (0.115 + lift, ankle, y, 0.063, 0.055),
            ],
            pants * 0.89,
        )


def _arm(m, side, stride, width, slim, shirt, skin, tee):
    s = side
    x = -s * stride
    y = 0.196 * width * (1 - 0.1 * slim) * s
    elbow = -0.023 + x * 0.44
    wrist = x * 0.91 + 0.088
    ey, wy = y * 1.19, y * 1.23
    rise = abs(wrist) * 0.19
    rows = [
        (0.841 + rise, wrist, wy, 0.035, 0.029),
        (0.93 + rise, 0.7 * wrist + 0.3 * elbow, wy * 0.99, 0.043, 0.038),
        (1.047 + rise * 0.55, 0.32 * wrist + 0.68 * elbow, ey * 1.04, 0.053, 0.049),
        (1.125, elbow, ey, 0.054, 0.047),
        (1.19, elbow * 0.85, ey * 0.98, 0.061, 0.052),
        (1.253, elbow * 0.72, ey * 0.94, 0.063, 0.054),
        (1.337, elbow * 0.36 + 0.006, y * 1.07, 0.068, 0.061),
        (1.393, 0.004, y, 0.073, 0.06),
        (1.431, 0.005, y * 0.94, 0.061, 0.05),
        (1.455, 0.01, y * 0.89, 0.038, 0.032),
    ]
    if tee:
        m.profile(rows[:7], skin)
    m.profile(
        [
            (z, cx, cy, a + 0.012, b + 0.013)
            for z, cx, cy, a, b in rows[5 if tee else 0 :]
        ],
        shirt,
    )
    if not tee:
        m.profile(
            [
                (0.829 + rise, wrist, wy, 0.046, 0.043),
                (0.86 + rise, wrist, wy, 0.05, 0.047),
            ],
            shirt * 0.8,
        )
    hx, hz = wrist + 0.012, 0.79 + rise
    m.oval((hx, wy, hz + 0.013), (0.041, 0.022, 0.062), skin)
    for j, length in enumerate([0.051, 0.065, 0.069, 0.062]):
        px = hx + (j - 1.5) * 0.017
        m.cord(
            [
                (px, wy, hz - 0.018),
                (px + 0.002, wy - 0.006 * s, hz - 0.049),
                (px + 0.005, wy - 0.02 * s, hz - 0.018 - length),
            ],
            0.0074,
            skin,
            6,
        )
    m.cord(
        [
            (hx + 0.023, wy - 0.007 * s, hz + 0.022),
            (hx + 0.047, wy - 0.011 * s, hz - 0.006),
            (hx + 0.048, wy - 0.024 * s, hz - 0.028),
        ],
        0.011,
        skin,
    )


def make_person(index, *, mesh_type=_Mesh):
    """Return triangles (N, 3, 3) in metres and sRGB colours (N, 3)."""
    height, width, slim, stride, turn, *palette, outfit = _LOOKS[index]
    shirt, pants, skin, hair, shoe, trim = map(_colour, palette)
    m = mesh_type()
    hip = 0.174 * width
    shoulders = (0.209 - 0.022 * slim) * width
    dress = outfit == "dress"
    for s in (-1, 1):
        _leg(m, s, stride, slim, pants, skin, shoe, dress)
        _arm(m, s, stride, width, slim, shirt, skin, outfit in ("tee", "dress"))
    m.profile(
        [
            (0.835, -0.021, 0, 0.087, hip * 0.7),
            (0.9, -0.022, 0, 0.119, hip),
            (1.0, -0.01, 0, 0.116, hip * 0.96),
            (1.05, -0.005, 0, 0.1, hip * 0.9),
        ],
        pants,
    )
    rows = [
        (0.922, -0.015, 0, 0.144, hip * 1.105),
        (0.959, -0.008, 0, 0.144, hip * 1.1),
        (1.04, -0.004, 0, 0.134, hip * 1.06),
        (1.129, 0.002, 0, 0.125 - 0.015 * slim, hip * 0.97),
        (1.228, 0.006, 0, 0.131, shoulders * 0.89),
        (1.296, 0.013, 0, 0.135, shoulders * 0.92),
        (1.394, 0.01, 0, 0.119, shoulders),
        (1.435, 0.013, 0, 0.106, shoulders * 0.96),
        (1.468, 0.018, 0, 0.089, 0.111),
        (1.48, 0.017, 0, 0.084, 0.081),
    ]
    if outfit == "coat" or dress:
        bottom = 0.447 if dress else 0.755
        rows[:0] = [
            (bottom, 0.045, 0, 0.203, 0.232),
            (bottom + 0.05, 0.04, 0, 0.191, 0.226),
            (0.847, -0.015, 0, 0.158, hip * 1.17),
        ]
    m.profile(rows, shirt, 20, 0.93)
    m.profile(
        [
            (1.427, 0.016, 0, 0.078, 0.069),
            (1.499, 0.019, 0, 0.066, 0.058),
            (1.579, 0.016, 0, 0.066, 0.063),
        ],
        skin,
    )
    m.profile(
        [
            (1.46, 0.017, 0, 0.094, 0.09),
            (1.478 if dress else 1.504, 0.021, 0, 0.078, 0.071),
        ],
        shirt * 0.8,
    )
    if outfit in ("pack", "coat", "scarf"):
        m.cord([(x + a + 0.002, 0, z) for z, x, _, a, _ in rows], 0.004, shirt * 0.51)
    if outfit == "coat" or dress:
        m.profile(
            [
                (1.088, -0.002, 0, 0.137, hip * 1.051),
                (1.122, 0.002, 0, 0.131, hip * 1.022),
            ],
            trim * 0.83,
            20,
            0.9,
        )
    if outfit == "coat":
        for s in (-1, 1):
            m.cord(
                [(0.107, s * 0.122, 0.907), (0.092, s * 0.148, 0.979)],
                0.008,
                shirt * 0.65,
            )
        for z in [1.195, 1.259, 1.323]:
            m.oval(
                (
                    np.interp(z, [r[0] for r in rows], [r[1] + r[3] for r in rows]),
                    0.012,
                    z,
                ),
                (0.006, 0.009, 0.009),
                trim * 0.69,
                8,
                4,
            )
    if outfit == "scarf":
        m.oval((0.021, 0, 1.473), (0.111, 0.129, 0.065), trim, 16)
        m.profile(
            [
                (1.137, 0.146, -0.053, 0.014, 0.037),
                (1.289, 0.158, -0.049, 0.019, 0.041),
                (1.37, 0.137, -0.041, 0.024, 0.042),
                (1.474, 0.103, 0, 0.025, 0.05),
            ],
            trim,
        )
    if outfit == "pack":
        m.profile(
            [
                (1.057, -0.18, 0, 0.064, 0.114),
                (1.09, -0.181, 0, 0.093, 0.146),
                (1.32, -0.166, 0, 0.093, 0.135),
                (1.423, -0.129, 0, 0.056, 0.117),
                (1.446, -0.12, 0, 0.044, 0.084),
            ],
            trim,
            16,
            0.63,
        )
        m.profile(
            [(1.107, -0.249, 0, 0.042, 0.111), (1.251, -0.231, 0, 0.05, 0.107)],
            trim * 0.8,
            14,
            0.6,
        )
        for s in (-1, 1):
            m.cord(
                [
                    (-0.156, 0.11 * s, 1.393),
                    (0.014, 0.114 * s, 1.455),
                    (0.097, 0.112 * s, 1.421),
                    (0.119, 0.115 * s, 1.357),
                    (0.117, 0.117 * s, 1.268),
                    (0.074, 0.15 * s, 1.208),
                    (0.013, 0.182 * s, 1.165),
                    (-0.13, 0.145 * s, 1.136),
                ],
                0.017,
                trim * 0.79,
            )
    if outfit == "bag":
        m.cord(
            [
                (-0.093, -0.157, 0.944),
                (-0.136, 0, 1.177),
                (-0.087, 0.097, 1.421),
                (0.047, 0.111, 1.455),
                (0.105, 0.087, 1.404),
                (0.137, 0.064, 1.343),
                (0.151, 0.026, 1.28),
                (0.143, 0, 1.236),
                (0.134, -0.041, 1.165),
                (0.122, -0.089, 1.098),
                (0.107, -0.138, 1.024),
                (0.069, -0.178, 0.961),
            ],
            0.015,
            trim,
        )
        m.profile(
            [
                (0.756, -0.102, -0.193, 0.131, 0.043),
                (0.79, -0.1, -0.197, 0.149, 0.057),
                (0.974, -0.093, -0.187, 0.128, 0.046),
            ],
            trim,
            14,
            0.52,
        )
    _head(m, index, skin, hair, turn, slim, trim)
    tri = np.concatenate(m.tri)
    tri[:, :, 2] -= tri[:, :, 2].min()
    tri *= height / tri[:, :, 2].max()
    return tri.astype(np.float32), np.clip(np.concatenate(m.rgb), 0, 255).astype(
        np.uint8
    )
