"""Six seeded autumn tree forms. ENU local metres. Angles in radians."""

import numpy as np

UP = np.array([0.0, 0.0, 1.0])
TURN = np.pi * (3 - np.sqrt(5))


def unit(v):
    return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def sweep(path, width, sides, rng, root=False):
    """Transport bark contours and project along arc length, 1.5 m per tile."""
    path = np.asarray(path)
    t = unit(np.gradient(path, axis=0))
    x = np.eye(3)[np.argmin(abs(t[0]))]
    phi = np.arange(sides) * np.pi * 2 / sides
    irregular = rng.uniform(0.942, 1.058, sides)
    rings = []
    for i, (p, d, r) in enumerate(zip(path, t, width, strict=True)):
        y = unit(np.cross(d, x))
        x = np.cross(y, d)
        spoke = np.outer(np.cos(phi), x) + np.outer(np.sin(phi), y)
        flare = (
            (1 + 0.58 * np.maximum(0, np.sin(5 * phi + 0.47)) ** 2 * max(0, 1 - i / 3))
            if root
            else 1.0
        )
        ring = p + spoke * (irregular * r * flare)[:, None]
        if root and i == 0:
            ring[:, 2] = -0.055
        rings.append(ring)
    rings = np.array(rings)
    z = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    uv = np.stack(
        np.broadcast_arrays(
            np.linspace(0, 2 * np.pi * np.mean(width), sides + 1)[None, :], z[:, None]
        ),
        -1,
    ) / 1.50 + rng.uniform(0, 1, 2)

    def faces(a):
        return np.stack(
            [a[:-1, :-1], a[:-1, 1:], a[1:, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]],
            axis=2,
        ).reshape(-1, 3, a.shape[-1])

    tri = faces(np.concatenate([rings, rings[:, :1]], axis=1))
    st = faces(uv)
    tint = np.repeat(np.tile(rng.uniform(0.92, 1.07, sides), len(path) - 1), 2)[
        :, None
    ] * np.array([155, 142, 128])
    return tri, tint, st


def leaf_fans(shoots, index, rng):
    """Leaves attach to actual terminal shoots, each blade folded on a midrib."""
    a, b = np.array(shoots).transpose(1, 0, 2)
    count = 14 if index >= 4 else 12
    n = len(a)
    phase = rng.uniform(0, 2 * np.pi, (n, 1)) + TURN * np.arange(count)
    t = np.linspace(0.08, 1, count)[None, :, None]
    root = (a[:, None] + t * (b - a)[:, None]).reshape(-1, 3)
    direction = phase.ravel()
    elev = rng.normal(0.15, 0.48, n * count)
    forward = unit(np.stack([np.cos(direction), np.sin(direction), elev], 1))
    across = unit(
        np.stack(
            [-np.sin(direction), np.cos(direction), rng.normal(0, 0.49, len(root))], 1
        )
    )
    normal = unit(np.cross(forward, across))
    length = rng.uniform(0.124, 0.226, (len(root), 1))
    half = length * rng.uniform(0.34, 0.50, length.shape)
    base = root
    mid = base + forward * length * 0.46
    tip = base + forward * length - UP * length * rng.uniform(0.04, 0.27, length.shape)
    left = mid + across * half + normal * length * 0.069 - forward * 0.013
    right = mid - across * half + normal * length * 0.11
    # Broad shoulders above the petiole and a drooping point.
    lower = base + forward * length * 0.22 + normal * length * 0.042
    ring = np.stack(
        [
            base,
            lower - across * half * 0.77,
            right + forward * length * 0.13,
            tip,
            left + forward * length * 0.15,
            lower + across * half * 0.71,
        ],
        1,
    )
    st = np.array(
        [[0.5, 0], [0.115, 0.22], [0, 0.59], [0.5, 1], [1, 0.61], [0.855, 0.22]]
    )
    tri = np.stack(
        [ring, np.roll(ring, -1, axis=1), np.broadcast_to(mid[:, None], ring.shape)], 2
    ).reshape(-1, 3, 3)
    uv = np.tile(
        np.stack(
            [st, np.roll(st, -1, axis=0), np.broadcast_to([0.5, 0.46], st.shape)], 1
        ),
        (len(root), 1, 1),
    )
    # Store pigment, exposure and mottling seeds in sRGB. Group leaves by shoot.
    autumn = (
        [0.57, 0.24, 0.68, 0.34, 0.33, 0.57][index]
        + np.repeat(rng.normal(0, 0.132, n), count)
        + rng.normal(0, 0.075, len(root))
    )
    edge = np.clip(np.linalg.norm(root[:, :2], axis=1) / 2.82, 0, 1)
    light = (
        0.30
        + 0.28 * edge
        + 0.31 * np.clip((root[:, 2] - 2.6) / 5, 0, 1)
        + rng.normal(0, 0.083, len(root))
    )
    rgb = np.stack([autumn, light, rng.random(len(root))], 1).clip(0.05, 0.99) * 255
    return tri, np.repeat(rgb, 6, axis=0), uv


def make(index):
    rng = np.random.default_rng(46902 + index)
    z = np.array(
        [
            0,
            0.11,
            0.26,
            0.54,
            1.11,
            1.69,
            2.09,
            2.43,
            2.85,
            3.35,
            3.82,
            4.52,
            5.16,
            5.82,
            6.57,
            7.04,
        ]
    )
    trunk = np.cumsum(rng.normal(0, 0.046, (len(z), 3)), axis=0)
    trunk[:3] = 0
    trunk[:, 2] = z
    bark = [
        sweep(
            trunk,
            [
                0.252,
                0.227,
                0.193,
                0.171,
                0.161,
                0.156,
                0.149,
                0.136,
                0.126,
                0.107,
                0.101,
                0.08,
                0.064,
                0.049,
                0.023,
                0.004,
            ],
            22,
            rng,
            True,
        )
    ]
    shoots = []
    phase = rng.random() * 6.28
    span = [2.58, 2.09, 2.54, 2.21, 4.43, 4.97][index]
    branches = 16 if index >= 4 else 15
    for i in range(branches):
        f = i / (branches - 1)
        az = phase + TURN * i + rng.uniform(-0.24, 0.24)
        ray = np.array([np.cos(az), np.sin(az), 0])
        side = np.cross(UP, ray)
        start = trunk[6 + i // 2]
        length = (
            span
            * np.interp(f, [0, 0.21, 0.57, 0.98], [0.68, 0.96, 1, 0.285])
            * rng.uniform(0.78, 1.08)
        )
        if index >= 4:
            swing = rng.uniform(-0.72, 0.84)
            end = (
                ray * length
                + side * swing
                + UP * (3.34 + 3.61 * f + rng.uniform(-0.45, 0.47))
            )
        else:
            end = ray * length + UP * (3.47 + 3.74 * f + rng.uniform(-0.26, 0.25))
        t = np.linspace(0, 1, 7)[:, None]
        limb = start * (1 - t) + t * end + 0.24 * np.sin(np.pi * t) * UP
        if index >= 4:
            # A short, upward leader bends out over the lawn. Older lower
            # limbs carry more weight and droop before turning up again.
            bend = np.sin(t * np.pi)
            limb += bend * (side * swing * 0.55 - ray * length * 0.123)
            limb += np.sin(t * 2 * np.pi) * UP * (0.31 - f * 0.19)
        limb[1:-1] += rng.normal(0, 0.082, (5, 3))
        bark.append(sweep(limb, np.linspace(0.084 - f * 0.048, 0.009, 7), 9, rng))
        for j in range(6):
            sign = (-1) ** j
            foot = limb[1 + j]
            head = (
                limb[min(j + 3, 6)]
                + sign * side * rng.uniform(0.32, 0.87)
                + ray * rng.uniform(-0.19, 0.46)
                + UP * rng.uniform(0.05, 0.59)
            )
            secondary = np.linspace(foot, head, 4)
            secondary[1:3] += rng.normal(0, 0.087, (2, 3))
            bark.append(sweep(secondary, [0.033, 0.024, 0.014, 0.005], 6, rng))
            for k in range(6):
                a = az + TURN * k + rng.normal(0, 0.15)
                v = np.array([np.cos(a), np.sin(a), rng.uniform(-0.31, 1.08)])
                p = secondary[1 + k // 3]
                q = head + v * rng.uniform(0.19, 0.75 if index >= 4 else 0.54)
                bark.append(sweep([p, q], [0.011, 0.0035], 4, rng))
                for h in range(3):
                    x = p + (q - p) * (0.50 + 0.25 * h)
                    y = x + unit(rng.normal(size=3) + 0.34 * v) * rng.uniform(
                        0.24, 0.436
                    )
                    if rng.random() < 0.105:
                        continue
                    bark.append(sweep([x, y], [0.0048, 0.002], 3, rng))
                    shoots.append((x, y))
    return {
        "bark": tuple(np.concatenate(v) for v in zip(*bark, strict=True)),
        "foliage": leaf_fans(shoots, index, rng),
    }
