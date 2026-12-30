"""First-pass architectural PBR maps for the pinned CityForge FBX projection.

Run from the project root with .venv/Scripts/python.exe scripts/unreal/finish_maps.py.
Color multiplies the supplied vertex tint in linear space. Normal uses DirectX
tangent convention. Mask is linear (mortar coverage, roughness, occlusion).
No source imagery or baked lighting is used. All lengths are metres.
"""

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "demo/ocean-village/surfaces.json"
OUTPUT = ROOT / "runs/finish/maps"
RESOLUTION = {
    "brick": 1024,
    "buff": 1024,
    "ashlar": 2048,
    "tile": 2048,
    "stone": 2048,
    "clay": 2048,
}


def smooth(x):
    t = np.clip(x, 0, 1)
    return t * t * (3 - 2 * t)


def periodic(rng, shape, size):
    """Value noise with integer cycles in both axes and no duplicated edge pixels."""
    values = rng.standard_normal(shape, dtype=np.float32)
    for axis, count in enumerate(shape):
        u = (np.arange(size, dtype=np.float32) + 0.5) * (count / size)
        a = u.astype(np.int32)
        blend = smooth(u - a.astype(np.float32))
        if axis == 0:
            blend = blend[:, None]
        values = (1 - blend) * np.take(values, a, axis) + blend * np.take(
            values, (a + 1) % count, axis
        )
    return (values - values.mean()) / max(values.std(), 0.01)


def relief(height, width, depth):
    """Wrap centred differences at the seam, scaling by actual raster pitch."""
    n = height.shape[0]
    dx = (np.roll(height, 1, 1) - np.roll(height, -1, 1)) * (n / (2 * width))
    dy = (np.roll(height, 1, 0) - np.roll(height, -1, 0)) * (n / (2 * depth))
    length = np.sqrt(1 + dx * dx + dy * dy)
    return np.stack((dx / length, dy / length, 1 / length), axis=2) * 0.5 + 0.5


def generate(role, module, seed):
    n = RESOLUTION[role]
    rng = np.random.default_rng(seed)
    # See export.texture_coordinates. Stone mouldings and clay trim already
    # have individually modelled edges and share the 4 m fallback projection.
    width, depth = (
        (module["width"] * 8, module["height"] * 16) if module else (4.0, 4.0)
    )

    def field(period, vertical=None):
        rows = min(n, max(2, round(depth / (vertical or period))))
        cols = min(n, max(2, round(width / period)))
        return periodic(rng, (rows, cols), n)

    grit = rng.standard_normal((n, n), dtype=np.float32)
    pores = field(0.0045)
    fine = field(0.011)
    chips = smooth((pores + 0.57 * fine + 0.2 * grit - 1.66) / 1.05)
    aggregate = 0.52 * field(0.033) + 0.32 * fine + 0.16 * pores
    wash = 0.47 * field(0.32) + 0.31 * field(0.12) + 0.22 * field(0.041, 0.132)
    bed = field(0.074, 0.006) if role != "clay" else field(0.006, 0.069)
    rough = 0.78 + 0.045 * aggregate + 0.029 * wash + 0.025 * grit
    height = 0.000078 * grit + 0.000117 * pores + 0.00018 * aggregate - 0.00043 * chips
    value = 0.82 + 0.071 * aggregate + 0.057 * wash + 0.038 * grit - 0.154 * chips
    tint = 0.016 * fine + 0.014 * wash
    ao = 0.988 - 0.12 * chips
    mortar = np.zeros_like(value)

    if module:
        # Offset odd courses by half a unit. Small displacement, joint-width
        # variation and edge chips keep the mortar from reading as a grid.
        w, h, joint = (module[k] for k in ("width", "height", "joint"))
        slates = role == "tile"
        cut = role == "ashlar"
        axis = (np.arange(n, dtype=np.float32) + 0.5) / n
        v = 16 * axis[:, None] + (0.00065 * aggregate + 0.00038 * fine) / h
        course = np.floor(v).astype(np.int32)
        u = 8 * axis[None, :] + 0.5 * (course % 2).astype(np.float32)
        shifts = rng.uniform(-0.014, 0.014, 16).astype(np.float32)
        u += shifts[course % 16] + (0.00062 * fine + 0.00034 * pores) / w
        col = np.floor(u).astype(np.int32)

        def per_unit():
            return rng.standard_normal((16, 8), dtype=np.float32)[course % 16, col % 8]

        fx = u - col.astype(np.float32)
        fy = v - course.astype(np.float32)
        ex, ey = np.minimum(fx, 1 - fx) * w, np.minimum(fy, 1 - fy) * h
        edge = np.minimum(ex, ey) - (0.0012 * fine + 0.0037 * chips)
        edge -= np.maximum(0, 0.009 - np.maximum(ex, ey)) * 0.42
        tone, hue = per_unit(), per_unit()
        if slates:
            # A course tips outwards towards its lower lip, then drops at
            # the next headlap. The UV projection is planar on shallow roofs.
            face = smooth((edge - 0.00045) / 0.006)
            height += face * (0.0028 + 0.006 * fy + 0.00056 * tone)
            height += 0.00022 * bed
            value += 0.092 * tone + 0.025 * bed - (1 - face) * 0.30
            rough += -0.11 + 0.043 * hue
            ao *= 0.60 + 0.40 * face
            tint += 0.028 * hue
        else:
            seam = edge - joint * 0.5
            face = smooth((seam + 0.0009) / 0.003)
            bevel = smooth((seam + 0.0016) / (0.0064 if cut else 0.005))
            mortar = (1 - face) * np.clip(0.91 + 0.061 * wash + 0.071 * grit, 0.56, 1)
            recess = 0.0035 if cut else 0.0029
            height += bevel * (recess + 0.00039 * tone + 0.00011 * bed)
            # A fine rough bed in the joint, with eroded edges on fired faces.
            height += 0.000077 * grit * (1 - face)
            value += (0.060 if cut else 0.100) * tone * face
            value += (0.037 if cut else 0.024) * bed * face
            value -= 0.064 * (face - bevel)
            tint += (0.019 if cut else 0.053) * hue * face
            rough += 0.044 * hue * face + (1 - face) * 0.11
            ao *= 0.78 + 0.22 * bevel
    else:
        # Avoid fictitious block divisions on window keystones, cills and
        # continuous clay flashings. Give them fine strata and polish variation.
        if role == "clay":
            rough -= 0.102
            height += 0.00013 * bed
            value += 0.036 * bed
            tint += 0.014 * aggregate
        else:
            height += 0.000085 * bed
            value += 0.019 * bed + 0.031 * fine
            rough += 0.031 * fine

    rgb = np.stack((value + tint, value - 0.32 * tint, value - 0.9 * tint), axis=2)
    rgb = np.clip(rgb, 0.11, 1.0)
    color = 1.055 * np.power(rgb, 1 / 2.4) - 0.055
    mask = np.stack((mortar, np.clip(rough, 0.45, 0.98), ao), axis=2)
    return {"Color": color, "Normal": relief(height, width, depth), "Mask": mask}


def bake(output=OUTPUT):
    output.mkdir(parents=True, exist_ok=True)
    modules = json.loads(RULES.read_bytes())["modules"]
    files = []
    for i, role in enumerate(RESOLUTION):
        for kind, values in generate(role, modules.get(role), 110840 + i).items():
            if not np.isfinite(values).all():
                raise ValueError(f"Non-finite pixels in {role} {kind}")
            data = np.rint(np.clip(values, 0, 1) * 255).astype(np.uint8)
            path = output / f"T_F_{role}_{kind}.png"
            Image.fromarray(data).save(path, compress_level=2)
            with Image.open(path) as im:
                if im.mode != "RGB" or im.size != (RESOLUTION[role],) * 2:
                    raise ValueError(path)
                im.verify()
            files.append(
                {
                    "role": role,
                    "kind": kind,
                    "file": path.name,
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                }
            )
        print(role, RESOLUTION[role], "px", flush=True)
    manifest = {
        "modules_sha256": hashlib.sha256(RULES.read_bytes()).hexdigest(),
        "files": files,
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    bake()
