"""Original UK street vehicles. Coordinates in metres, +X forward, +Y left."""

from collections import defaultdict
from math import cos, pi, sin, sqrt

import numpy as np

BLACK = (21, 24, 27)
RUBBER = (32, 33, 34)
GLASS = (31, 48, 59)
CHROME = (192, 201, 208)
RIM = (134, 142, 151)
WHITE = (229, 235, 236)
RED = (157, 12, 18)


def make_car(index, *, split_wheels=False):
    """Build a street vehicle, optionally keeping the drivetrain groups separate.

    The split version leaves wheel positions in chassis space, and the plates
    blank for the detailed drive car registration.
    """
    kind = index % 3
    paint = [
        (161, 28, 36),
        (36, 61, 90),
        (223, 223, 213),
        (54, 97, 109),
        (157, 164, 170),
        (53, 54, 59),
    ][index]
    # Length, width, roof height, wheel radius, track along X, sill height.
    length, width, height, radius, axle, sill = (
        (4.05, 1.77, 1.48, 0.306, 1.28, 0.155),
        (4.70, 1.85, 1.43, 0.327, 1.415, 0.145),
        (4.47, 1.89, 1.65, 0.365, 1.36, 0.202),
    )[kind]
    half = width / 2
    end = length / 2 - 0.155
    wheel_x = (-axle, axle)
    well = radius + 0.057
    waist = height * 0.637 + 0.016
    roof = height - 0.053
    # Glass envelope, rear to front. The tailgate is steeper on the hatch.
    a, b, c, d = (
        (-1.76, -1.42, 0.32, 1.16),
        (-1.72, -0.86, 0.28, 1.26),
        (-1.93, -1.50, 0.47, 1.31),
    )[kind]
    panels = defaultdict(list)
    colours = defaultdict(list)

    def patch(role, color, fn, us, vs, reverse=False):
        """Tessellate parametric patch with winding dU cross dV."""
        rows = np.asarray([[fn(u, v) for v in vs] for u in us], dtype=float)
        p, q, r, s = rows[:-1, :-1], rows[1:, :-1], rows[1:, 1:], rows[:-1, 1:]
        tris = np.stack((p, q, r, p, r, s), axis=2).reshape(-1, 3, 3)
        panels[role].append(tris[:, ::-1] if reverse else tris)
        colours[role].append(np.tile(color, (len(tris), 1)))

    def box(role, color, centre, size, angle=0):
        x, y, z = centre
        dx, dy, dz = (t / 2 for t in size)

        # Optional rotation around Y for wheel spokes and wiper blades.
        def point(i, j, k):
            return (
                x + i * dx * cos(angle) - k * dz * sin(angle),
                y + j * dy,
                z + i * dx * sin(angle) + k * dz * cos(angle),
            )

        for side in (-1, 1):
            for face in (
                lambda u, v, side=side: point(side, u, v),
                lambda u, v, side=side: point(v, side, u),
                lambda u, v, side=side: point(u, v, side),
            ):
                patch(role, color, face, (-1, 1), (-1, 1), side < 0)

    def belt(x):
        return waist - 0.052 * x / end - 0.061 * (x / end) ** 4

    def side_width(x):
        return half - 0.058 * (x / end) ** 6

    def arch_bottom(x):
        dist = min(abs(x - k) for k in wheel_x)
        return radius + sqrt(max(well**2 - dist**2, 0)) if dist <= well + 1e-7 else sill

    # Rows of a gently crowned sill and shoulder, normalized to clear the arches.
    folds = [
        (0, -0.056),
        (0.068, -0.025),
        (0.14, -0.013),
        (0.32, -0.018),
        (0.68, -0.005),
        (0.74, 0.0),
        (0.763, -0.006),
        (0.925, -0.011),
        (1, -0.043),
    ]

    def flank(x, n, side):
        level, inset = folds[n]
        bottom = arch_bottom(x)
        return x, side * (side_width(x) + inset), bottom + level * (belt(x) - bottom)

    xs = list(np.linspace(-end, end, 30))
    for cx in wheel_x:
        xs = [x for x in xs if abs(x - cx) > well + 0.023]
        xs += [cx - well - 0.022, cx + well + 0.022]
        xs += [cx - well * cos(v) for v in np.linspace(0, pi, 23)]
    xs = sorted(xs)
    for side in (-1, 1):
        patch(
            "body",
            paint,
            lambda x, i, side=side: flank(x, i, side),
            xs,
            range(len(folds)),
            side > 0,
        )
        patch(
            "rubber",
            BLACK,
            lambda x, v, side=side: (
                x,
                side * (side_width(x) - 0.056 - v),
                arch_bottom(x),
            ),
            xs,
            (0, 0.25),
            side > 0,
        )
        box(
            "rubber",
            BLACK,
            (0, side * (half - 0.053), sill + 0.016),
            (2 * (axle - well - 0.025), 0.049, 0.053),
        )
        box(
            "metal",
            RIM,
            (0, side * (half - 0.027), sill + 0.04),
            (2 * (axle - well - 0.045), 0.012, 0.014),
        )
    box("rubber", BLACK, (0, 0, sill + 0.036), (2 * end, width - 0.48, 0.055))

    # Pressed bumper fascia wraps the corners, with a curved upper edge.
    for sign in (-1, 1):
        x = sign * end

        def cap(t, n, x=x, sign=sign):
            _, w, z = flank(x, n, 1)
            return (
                sign * (end + (0.155 - 0.027 * (n / 8 - 0.6) ** 2) * (1 - t**6)),
                w * t,
                z + 0.047 * (1 - t * t) * (n / 8) ** 3,
            )

        patch("body", paint, cap, np.linspace(-1, 1, 33), range(len(folds)), sign < 0)

        def bridge(t, v, x=x, cap=cap):
            x_outer, y, z = cap(t, 8)
            return x_outer * (1 - v) + x * v, y, z + 0.006 * v * (1 - t * t)

        patch("body", paint, bridge, np.linspace(-1, 1, 33), (0, 1), sign < 0)

        # Overlay follows the bumper swell rather than a flat rectangular decal.
        def trim(role, color, u0, u1, z0, z1, depth, slant=0, taper=0, sign=sign, x=x):
            def point(u, v):
                t = u * (1 - taper * v)
                return (
                    sign * (end + 0.155 * (1 - t**6) + depth),
                    t * (side_width(x) - 0.010),
                    z0 + (z1 - z0) * v + slant * abs(t),
                )

            patch(
                role,
                color,
                point,
                np.linspace(u0, u1, max(2, int(13 * (u1 - u0)))),
                (0, 1),
                sign < 0,
            )

        top = belt(x)
        trim(
            "rubber", BLACK, -0.91, 0.91, sill + 0.018, sill + 0.094, 0.004, taper=0.06
        )
        if sign > 0:
            trim(
                "rubber",
                BLACK,
                -0.52,
                0.52,
                sill + 0.093,
                top - 0.083,
                0.007,
                taper=0.14,
            )
            for z in np.arange(sill + 0.116, top - 0.094, 0.043):
                trim("metal", (56, 65, 71), -0.444, 0.444, z, z + 0.008, 0.012)
            trim("metal", CHROME, -0.51, 0.51, top - 0.098, top - 0.079, 0.016)
        for side in (-1, 1):
            lo, hi = sorted((side * 0.45, side * 0.948))
            trim("rubber", BLACK, lo, hi, top - 0.254, top - 0.108, 0.011, slant=0.083)
            trim(
                "light",
                (153, 171, 187) if sign > 0 else RED,
                lo + 0.014,
                hi - 0.014,
                top - 0.235,
                top - 0.122,
                0.018,
                slant=0.083,
            )
            trim(
                "light",
                WHITE if sign > 0 else (245, 41, 26),
                lo + 0.027,
                hi - 0.027,
                top - 0.220,
                top - 0.198,
                0.023,
                slant=0.083,
            )
            lo, hi = sorted((side * 0.63, side * 0.865))
            trim("rubber", BLACK, lo, hi, sill + 0.085, sill + 0.193, 0.009)
            trim(
                "light",
                RIM if sign > 0 else RED,
                lo + 0.025,
                hi - 0.025,
                sill + 0.118,
                sill + 0.144,
                0.014,
            )
        # Reflective UK number plate, synthetic registration glyphs.
        plate_z = top - 0.313
        box(
            "rubber",
            BLACK,
            (sign * (length / 2 + 0.014), 0, plate_z),
            (0.026, 0.548, 0.13),
        )
        box(
            "light",
            WHITE if sign > 0 else (245, 182, 36),
            (sign * (length / 2 + 0.029), 0, plate_z),
            (0.012, 0.52, 0.111),
        )
        for j in range(0 if split_wheels else 7):
            y = (j - 3) * 0.063 + (0.021 if j > 3 else 0)
            for offset in (-0.016, 0.016):
                box(
                    "rubber",
                    BLACK,
                    (sign * (length / 2 + 0.036), y + offset, plate_z),
                    (0.005, 0.009, 0.067),
                )
            for k in (-1, 0, 1):
                if (j + k + index) % 4:
                    box(
                        "rubber",
                        BLACK,
                        (sign * (length / 2 + 0.036), y, plate_z + k * 0.03),
                        (0.005, 0.036, 0.009),
                    )

    # Bonnet, front and rear glass and radiused roofline share the same section.
    profile = [
        (-end, belt(-end), 0),
        (a, belt(a) + 0.009, 0),
        (a + 0.048, belt(a) + 0.06, 0.06),
        (b - 0.064, roof - 0.049, 0.92),
        (b, roof - 0.021, 1),
        (b + 0.14, roof - 0.006, 1),
        ((b + c) / 2, roof, 1),
        (c - 0.13, roof - 0.007, 1),
        (c, roof - 0.026, 0.966),
        (c + 0.066, roof - 0.060, 0.905),
        (d - 0.068, belt(d) + 0.063, 0.073),
        (d, belt(d) + 0.018, 0),
        ((end + d) / 2, (belt(d) + belt(end)) * 0.5 + 0.025, 0),
        (end, belt(end), 0),
    ]

    def roof_point(i, t):
        x, z, f = profile[i]
        return x, t * (side_width(x) - 0.043 - 0.164 * f), z + 0.053 * (1 - t * t)

    ts = np.linspace(-1, 1, 17)
    for first, last, glazing in [
        (0, 2, False),
        (2, 3, True),
        (3, 9, False),
        (9, 10, True),
        (10, 13, False),
    ]:
        if glazing:
            patch("window", GLASS, roof_point, (first, last), ts[1:-1])
            for side in (-1, 1):
                patch(
                    "body",
                    paint,
                    roof_point,
                    (first, last),
                    (side * 0.875, side),
                    side < 0,
                )
        else:
            patch("body", paint, roof_point, range(first, last + 1), ts)
    for side in (-1, 1):

        def shoulder(i, v, side=side):
            x, y, z = roof_point(i, side)
            return (
                x,
                side * (side_width(x) - 0.043) * (1 - v) + y * v,
                belt(x) * (1 - v) + z * v,
            )

        patch("body", paint, shoulder, range(len(profile)), (0, 1), side > 0)

        # Side windows with chrome weatherstrip and two black posts.
        def sideglass(u, v, lift=0.019, side=side):
            x0 = (a + 0.168) * (1 - v) + (b + 0.097) * v
            x1 = (d - 0.151) * (1 - v) + (c - 0.028) * v
            x = x0 + u * (x1 - x0)
            z = (belt(x) + 0.029) * (1 - v) + (roof - 0.073 + 0.14 * u * (1 - u)) * v
            w = side_width(x) - 0.043 - 0.164 * (z - belt(x)) / (roof - belt(x)) + lift
            return x, side * w, z

        for u0, u1, glazed in [
            (0, 0.154, True),
            (0.154, 0.17, False),
            (0.17, 0.495, True),
            (0.495, 0.532, False),
            (0.532, 1, True),
        ]:
            patch(
                "window" if glazed else "rubber",
                GLASS if glazed else BLACK,
                sideglass,
                np.linspace(u0, u1, 8),
                (0, 0.5, 1),
                side > 0,
            )
        for low, high in [(-0.026, 0.0), (0.992, 1.016)]:
            patch(
                "metal",
                CHROME,
                lambda u, v, sideglass=sideglass: sideglass(u, v, 0.022),
                np.linspace(0, 1, 22),
                (low, high),
                side > 0,
            )
        for x in (-0.854, -0.107):
            box(
                "rubber",
                BLACK,
                (x, side * (side_width(x) - 0.010), belt(x) - 0.086),
                (0.19, 0.024, 0.039),
            )
            box(
                "metal",
                CHROME,
                (x, side * (side_width(x) + 0.003), belt(x) - 0.082),
                (0.154, 0.015, 0.023),
            )
        x = d - 0.28
        box(
            "rubber",
            BLACK,
            (x, side * (half - 0.021), belt(x) + 0.047),
            (0.094, 0.18, 0.047),
        )

        def mirror(u, v, x=x, side=side):
            return (
                x + 0.102 * cos(u) * cos(v),
                side * (half + 0.077 + 0.131 * sin(u) * cos(v)),
                belt(x) + 0.105 + 0.071 * sin(v),
            )

        patch(
            "body",
            paint,
            mirror,
            np.linspace(0, 2 * pi, 17),
            np.linspace(-pi / 2, pi / 2, 9),
            side < 0,
        )
        box(
            "metal",
            CHROME,
            (x - 0.079, side * (half + 0.077), belt(x) + 0.105),
            (0.012, 0.159, 0.067),
        )

    groups = {"Chassis": (panels, colours)}
    # Tyres have an elliptical shoulder, separate rim lip, hub, spokes and brake.
    for cx in wheel_x:
        for side in (-1, 1):
            if split_wheels:
                panels, colours = defaultdict(list), defaultdict(list)
                key = ("F" if cx > 0 else "R") + ("L" if side > 0 else "R")
                groups[key] = (panels, colours)
            edge = half - 0.023

            def torus(role, color, section, count=32, edge=edge, side=side, cx=cx):
                def ring(theta, idx):
                    r, offset = section[idx]
                    return (
                        cx + r * cos(theta),
                        side * (edge + offset),
                        radius + r * sin(theta),
                    )

                patch(
                    role,
                    color,
                    ring,
                    np.linspace(0, 2 * pi, count + 1),
                    range(len(section)),
                    side > 0,
                )

            rim = radius * 0.675
            torus(
                "rubber",
                RUBBER,
                [
                    (rim, -0.215),
                    (radius - 0.037, -0.221),
                    (radius - 0.009, -0.195),
                    (radius, -0.158),
                    (radius, -0.054),
                    (radius - 0.007, -0.026),
                    (radius - 0.023, -0.005),
                    (radius - 0.045, 0.004),
                    (rim, 0),
                ],
            )
            torus(
                "metal",
                RIM,
                [
                    (rim, -0.205),
                    (rim, 0.004),
                    (rim - 0.008, 0.011),
                    (rim - 0.019, 0.006),
                    (rim - 0.021, -0.026),
                ],
            )
            torus("metal", (60, 66, 72), [(rim, -0.032), (0, -0.032)])
            torus(
                "metal",
                RIM,
                [(0, -0.026), (0.063, -0.026), (0.057, 0.011), (0, 0.011)],
                16,
            )
            spokes = (5, 9, 6)[kind]
            for j in range(spokes):
                angle = j * 2 * pi / spokes
                for off in [-0.086, 0.086]:
                    t = angle + off
                    box(
                        "metal",
                        CHROME,
                        (
                            cx + rim * 0.565 * cos(t),
                            side * (edge - 0.003),
                            radius + rim * 0.565 * sin(t),
                        ),
                        (rim * 0.78, 0.024, 0.014),
                        t,
                    )
            for j in range(5):
                t = 2 * pi * j / 5
                box(
                    "rubber",
                    BLACK,
                    (cx + 0.04 * cos(t), side * (edge + 0.014), radius + 0.04 * sin(t)),
                    (0.012, 0.008, 0.012),
                    t,
                )
    if split_wheels:
        return {name: _assemble(*parts) for name, parts in groups.items()}
    return _assemble(panels, colours)


def _assemble(panels, colours):
    result = {}
    for role, faces in panels.items():
        xyz = np.concatenate(faces)
        rgb = np.concatenate(colours[role]).astype(np.uint8)
        valid = (
            np.linalg.norm(
                np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0]), axis=1
            )
            > 1e-8
        )
        result[role] = xyz[valid], rgb[valid]
    return result
