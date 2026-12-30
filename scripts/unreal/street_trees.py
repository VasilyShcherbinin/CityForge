"""Deterministic summer street trees. Local Z is up, dimensions in metres.

The crown is built outwards from a leader, scaffold limbs and lateral branches.
Each twig carries six sprays of individually oriented leaves. Use a two-sided
material for the thin leaf surfaces. Both outputs use sRGB byte colours.
"""

import numpy as np

_UP = np.array([0.0, 0.0, 1.0])
_TURN = np.pi * (3 - np.sqrt(5))

# Crown radii at four heights, scaffold spread, top height and leaf pigment.
_FORMS = (
    ((1.48, 1.94, 1.70, 0.34), 0.66, 6.22, (90, 123, 54)),
    ((1.13, 1.63, 1.48, 0.22), 0.60, 6.52, (77, 112, 55)),
    ((1.85, 2.03, 1.59, 0.47), 0.72, 5.95, (104, 133, 58)),
    ((1.24, 1.98, 1.86, 0.57), 0.69, 6.15, (83, 119, 62)),
)


def _unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def _wood(path, widths, sides, rng, flare=False):
    """Sweep irregular rings, transporting the first axis around bends."""
    path = np.array(path)
    tangents = _unit(np.gradient(path, axis=0))
    axis = np.eye(3)[np.argmin(abs(tangents[0]))]
    angles = np.arange(sides) * (2 * np.pi / sides)
    grain = rng.uniform(0.93, 1.07, sides)
    rings = []
    for i, (p, t, width) in enumerate(zip(path, tangents, widths)):
        other = _unit(np.cross(t, axis))
        axis = np.cross(other, t)
        spoke = np.outer(np.cos(angles), axis) + np.outer(np.sin(angles), other)
        radius = grain * width
        if flare and i < 2:
            radius = radius * (1 + 0.42 * (2 - i) * (np.arange(sides) % 3 == 0))
        rings.append(p + radius[:, None] * spoke)
    if flare:
        rings[0][:, 2] = 0
    a, b = np.asarray(rings[:-1]), np.asarray(rings[1:])
    c, d = np.roll(a, -1, axis=1), np.roll(b, -1, axis=1)
    triangles = np.stack([a, c, b, c, d, b], axis=2).reshape(-1, 3, 3)
    # Longitudinal bands continue through successive rings.
    pigment = rng.uniform(0.78, 1.12, (sides, 1)) * [91, 79, 65]
    colors = np.tile(np.repeat(pigment, 2, axis=0), (len(path) - 1, 1))
    return triangles, colors


def _leaves(starts, ends, pigment, rng):
    """Six short paired shoots distributed along every outer twig."""
    starts, ends = np.asarray(starts), np.asarray(ends)
    shoot = np.arange(6)
    az = rng.uniform(0, 2 * np.pi, (len(starts), 1)) + _TURN * shoot
    t = np.linspace(0.33, 1.0, 6)
    reach = rng.uniform(0.10, 0.24, az.shape)
    lift = rng.uniform(-0.10, 0.16, az.shape)
    centres = starts[:, None] + t[None, :, None] * (ends - starts)[:, None]
    centres += np.stack([reach * np.cos(az), reach * np.sin(az), lift], axis=-1)
    centres = centres.reshape(-1, 3)
    count = len(centres)
    direction = az.reshape(-1, 1) + _TURN * shoot + rng.normal(0, 0.26, (count, 6))
    tilt = rng.uniform(-0.35, 0.65, (count, 1)) + rng.normal(0, 0.38, direction.shape)
    along = _unit(np.stack([np.cos(direction), np.sin(direction), tilt], axis=-1))
    roll = rng.normal(0, 0.52, direction.shape)
    across = _unit(np.stack([-np.sin(direction), np.cos(direction), roll], axis=-1))
    length = rng.uniform(0.123, 0.205, direction.shape)[..., None]
    width = length * rng.uniform(0.32, 0.54, length.shape)
    base = centres[:, None] + rng.normal(0, 0.028, along.shape)
    middle = base + 0.42 * length * along
    tip = base + length * along - 0.027 * _UP
    left, right = middle + width * across, middle - width * across
    tris = np.stack([base, right, left, left, right, tip], axis=2).reshape(-1, 3, 3)

    # Sheltered shoots are darker. New growth has a warmer yellow-green hue.
    outer = np.clip(np.linalg.norm(centres[:, :2], axis=1) / 2.5, 0, 1)
    exposure = 0.56 + 0.28 * outer + 0.23 * np.clip((centres[:, 2] - 3) / 4, 0, 1)
    brightness = exposure[:, None] * rng.uniform(0.79, 1.22, (count, 1))
    brightness = brightness * rng.uniform(0.86, 1.16, direction.shape)
    tint = rng.uniform(-0.28, 0.85, (count, 1)) * [24, 10, -12]
    rgb = brightness[..., None] * (pigment + tint[:, None, :])
    return tris, np.repeat(rgb.reshape(-1, 3), 2, axis=0)


def make_tree(index):
    """Return bark and foliage (N x 3 x 3 triangles, N x 3 colours) for one tree."""
    radii, spread, height, pigment = _FORMS[index]
    rng = np.random.default_rng(110840 + index)
    z = np.array(
        [0, 0.12, 0.44, 1.05, 1.65, 2.08, 2.42, 2.92, 3.54, 4.18, 4.94, 5.55, height]
    )
    leader = np.cumsum(rng.normal(0, 0.045, (len(z), 3)), axis=0)
    leader[:2] = 0
    leader[:, 2] = z
    widths = [
        0.21,
        0.168,
        0.147,
        0.14,
        0.137,
        0.124,
        0.111,
        0.096,
        0.076,
        0.065,
        0.048,
        0.028,
        0.009,
    ]
    wood = [_wood(leader, widths, 15, rng, flare=True)]
    starts, ends = [], []
    phase = rng.uniform(0, 2 * np.pi)
    for i, f in enumerate(np.linspace(0, 1, 12)):
        a = phase + i * _TURN + rng.normal(0, 0.14)
        ray = np.array([np.cos(a), np.sin(a), 0])
        side = np.cross(_UP, ray)
        radius = np.interp(f, [0, 0.35, 0.72, 1], radii) * rng.uniform(0.88, 1.09)
        h = 2.95 + f * (height - 2.95) + rng.uniform(-0.11, 0.11)
        origin = np.array([np.interp(h - 1.04, z, v) for v in leader.T])
        crown = origin + ray * radius + _UP * 1.04
        # Branch bases rise steeply before sweeping out into the light.
        t = np.linspace(0, 1, 7)
        limb = origin + np.outer(t**1.25, ray * radius) + np.outer(t**0.77, _UP * 1.04)
        limb[1:-1] += rng.normal(0, 0.055, (5, 3))
        wood.append(_wood(limb, np.linspace(0.073 - 0.04 * f, 0.009, 7), 7, rng))
        for j, offset in enumerate([-1, 1, -0.62, 0.58, 0]):
            bottom = limb[2 + j]
            centre = crown + side * offset * spread
            centre += ray * [-0.45, -0.39, -0.08, 0.05, 0.14][j]
            centre += rng.normal(0, 0.11, 3) + _UP * rng.uniform(-0.12, 0.46)
            path = np.linspace(bottom, centre, 4)
            path[1:3] += rng.normal(0, 0.05, (2, 3))
            wood.append(_wood(path, [0.026, 0.018, 0.012, 0.007], 5, rng))
            for k in range(7):
                angle = k * _TURN + a
                rise = rng.uniform(-0.24, 0.49)
                dist = rng.uniform(0.24, 0.51)
                direction = [np.cos(angle) * dist, np.sin(angle) * dist, rise]
                start, end = path[1 + k // 3], centre + direction
                wood.append(_wood([start, end], [0.009, 0.003], 4, rng))
                starts.append(start)
                ends.append(end)
    bark = tuple(np.concatenate(arrays) for arrays in zip(*wood))
    foliage = _leaves(starts, ends, pigment, rng)
    return {
        role: (tri, np.rint(rgb).astype(np.uint8))
        for role, (tri, rgb) in (("bark", bark), ("foliage", foliage))
    }
