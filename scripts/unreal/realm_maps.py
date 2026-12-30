"""Tileable Ocean Village street materials with a 4.8 metre period in world XY.

Colour is direct sRGB albedo. Import the normal as a DirectX normal texture
and the mask as linear RGB (joints or cracks, roughness, ambient occlusion).
All measurements below are in metres. The patterns are illustrative.
"""

import hashlib
import json
from pathlib import Path

import numpy as np
from finish_maps import periodic, relief, smooth
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

OUTPUT = Path(__file__).resolve().parents[2] / "runs/realm/maps"
PERIOD = 4.8
N = 2048


def fracture(rng):
    """Thin, irregular thermal cracks with tapering branches, wrapped at edges."""
    canvas = Image.new("L", (N, N))
    brush = ImageDraw.Draw(canvas)

    def branch(p, angle, length, weight, depth):
        steps = round(length / 0.016)
        for i in range(steps):
            angle += rng.normal(0, 0.14)
            direction = angle + rng.normal(0, 0.43)
            q = p + (0.016 * N / PERIOD) * np.array(
                (np.cos(direction), np.sin(direction))
            )
            width = weight * (1 - (i / steps) ** 3) * rng.uniform(0.78, 1.18)
            for dx in [-N, 0, N]:
                for dy in [-N, 0, N]:
                    brush.line(
                        (p[0] + dx, p[1] + dy, q[0] + dx, q[1] + dy),
                        fill=round(min(1, width) * 255),
                        width=max(1, round(width)),
                    )
            if depth and rng.random() < 0.035:
                branch(
                    q, angle + rng.choice([-1, 1]) * 1.1, length * 0.3, width * 0.67, 0
                )
            p = q % N

    for i in (1.72, 1.16, 0.87, 0.49, 0.33):
        branch(rng.uniform(0, N, 2), rng.uniform(0, np.pi * 2), i, 1.2 + i, 1)
    return gaussian_filter(np.asarray(canvas, dtype="f") / 255, 0.62, mode="wrap")


def material(role, seed):
    rng = np.random.default_rng(seed)

    def noise(scale):
        return periodic(rng, (round(PERIOD / scale),) * 2, N)

    dust = rng.standard_normal((N, N), dtype="f")
    grit = noise(0.0043)
    grain = noise(0.0105)
    stone = noise(0.026)
    bloom = 0.53 * noise(0.16) + 0.25 * noise(0.062) + 0.15 * stone
    patina = 0.44 * noise(0.70) + 0.32 * noise(0.31) + 0.33 * bloom
    damp = smooth((patina + 0.11 * stone + 0.06 * grain - 0.43) / 0.77)
    if role == "asphalt":
        # The fines sit between pale stone chips and small pockets of binder.
        # Roughness falls fastest on the exposed aggregate in damp patches.
        chips = smooth((0.68 * grit + 0.56 * grain + 0.26 * dust - 0.3) / 1.2)
        pits = smooth((-grit - 0.34 * grain - 0.29 * dust - 0.9) / 1.3)
        seam = fracture(rng) * np.clip(0.94 + 0.14 * grit, 0, 1)
        shoulder = gaussian_filter(seam, 3.8, mode="wrap")
        height = (
            0.00024 * dust
            + 0.00020 * grit
            + 0.00026 * grain
            + 0.00054 * chips
            - 0.00060 * pits
            - 0.0017 * seam
            - 0.0012 * shoulder
        ) * (1 - 0.47 * damp)
        value = (
            76
            + 3.2 * bloom
            + 4 * stone
            + 1.4 * patina
            + 6.5 * dust
            + 4 * grit
            + 29 * chips
            - 21 * pits
            - 33 * seam
            - 16 * shoulder
            - 12 * damp
        )
        warmth = -1.2 + 1.1 * bloom + 1.4 * patina + 3 * grain + 1.9 * grit
        rough = 0.785 + 0.049 * grit - 0.13 * chips - 0.41 * damp + 0.025 * bloom
        ao = 0.993 - 0.19 * pits - 0.35 * seam - 0.08 * shoulder
    else:
        # Eight by twelve staggered concrete flags, half lap. Perturb the
        # saw cuts slightly and chip the corners, retaining a repeating bond.
        axis = (np.arange(N, dtype="f") + 0.5) / N
        v = axis[:, None] * 12 + (0.00042 * stone + 0.00030 * grit) / 0.4
        row = np.floor(v).astype(np.int32)
        offsets = rng.uniform(-0.006, 0.006, 12).astype("f")
        u = 8 * axis[None, :] + 0.5 * (row % 2).astype("f") + offsets[row % 12]
        u += (0.00054 * grain + 0.00033 * grit) / 0.6
        col = np.floor(u).astype(np.int32)
        x, y = u - col.astype("f"), v - row.astype("f")
        a, b = 0.6 * np.minimum(x, 1 - x), 0.4 * np.minimum(y, 1 - y)
        edges = np.minimum(a, b) - np.maximum(0, 0.014 - np.maximum(a, b)) * 0.4
        pores = smooth((grit + 0.45 * dust + 0.37 * grain - 1.6) / 1.2)
        edges -= 0.003 * pores + 0.00037 * grit + 0.0004 * grain
        seam = 1 - smooth((edges - 0.0021) / 0.003)
        bevel = 1 - smooth((edges - 0.002) / 0.007)
        rim = 1 - smooth(edges / 0.022)
        tone, tint, lift = rng.standard_normal((3, 12, 8), dtype="f")[
            :, row % 12, col % 8
        ]
        height = (
            (1 - bevel) * (0.0048 + 0.00055 * lift)
            + 0.00010 * dust
            + 0.00013 * grit
            + 0.00020 * stone
            - 0.00069 * pores
            + 0.00039 * bloom
        )
        value = (
            152
            + 6.9 * tone
            + 4.2 * dust
            + 3.1 * grit
            + 3.3 * grain
            + 5.8 * bloom
            + 2.3 * patina
            - 24 * pores
            - 15 * damp
            - 13 * rim
            - 5 * bevel
        )
        value += seam * (74 + 5 * grit + 8 * dust + 10 * bloom - value)
        warmth = 5.8 + 2.0 * tint + 1.6 * grain + 1.4 * stone + 1.6 * patina
        rough = 0.723 + 0.035 * lift + 0.046 * grit + 0.15 * seam - 0.29 * damp
        ao = 0.996 - 0.12 * pores - 0.28 * seam - 0.07 * bevel

    color = np.stack((value + warmth, value, value - 1.17 * warmth), axis=2)
    mask = np.stack((seam, np.clip(rough, 0.24, 0.98), ao), axis=2)
    return {
        "Color": np.clip(color, 18, 225) / 255,
        "Normal": relief(height, PERIOD, PERIOD),
        "Mask": mask,
    }


def bake(output=OUTPUT):
    output.mkdir(parents=True, exist_ok=True)
    files = []
    for role, seed in [("asphalt", 442960), ("paving", 110840)]:
        for kind, pixels in material(role, seed).items():
            if not np.isfinite(pixels).all() or pixels.shape != (N, N, 3):
                raise ValueError((role, kind))
            path = output / f"T_R_{role}_{kind}.png"
            data = np.rint(np.clip(pixels, 0, 1) * 255).astype(np.uint8)
            Image.fromarray(data).save(path, compress_level=2)
            with Image.open(path) as decoded:
                if decoded.mode != "RGB" or not np.array_equal(
                    np.asarray(decoded), data
                ):
                    raise ValueError(path)
            files.append(
                {
                    "role": role,
                    "kind": kind,
                    "file": path.name,
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                }
            )
        print(role, N, "px", flush=True)
    manifest = {"period_m": PERIOD, "files": files}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    bake()
