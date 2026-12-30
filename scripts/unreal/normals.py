"""Generate tileable tangent normals for the optional Unreal daylight study."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

repo = Path(__file__).resolve().parents[2]
out = repo / "unreal/CityForge/Saved/SurfaceInputs"
modules = json.loads((repo / "demo/ocean-village/surfaces.json").read_text())["modules"]


def generate():
    out.mkdir(parents=True, exist_ok=True)
    n = 512
    y, x = (np.indices((n, n)) + 0.5) / n
    rng = np.random.default_rng(442960)
    for role in [*modules, "water", "stone", "asphalt"]:
        width = height = 4
        if role == "water":
            # Integral cycles keep the wave field continuous across UV seams.
            z = np.zeros_like(x)
            for _ in range(40):
                a, b = rng.integers(-14, 15), rng.integers(4, 46)
                z += 0.0035 / b * np.cos(2 * np.pi * (a*x + b*y + rng.random()))
        elif role in modules:
            m = modules[role]
            width, height = 8*m["width"], 16*m["height"]
            u = 8*x + 0.5*(np.floor(16*y) % 2)
            edge = np.minimum(abs((u + 0.5) % 1 - 0.5) * m["width"],
                              abs((16*y + 0.5) % 1 - 0.5) * m["height"])
            z = 0.003 * np.clip(edge / m["joint"], 0, 1)
            z += rng.normal(0, 0.00011, x.shape)
        else:
            z = rng.normal(0, 0.00055, x.shape)
        dx = (np.roll(z, 1, 1) - np.roll(z, -1, 1)) * n / (2*width)
        dy = (np.roll(z, 1, 0) - np.roll(z, -1, 0)) * n / (2*height)
        normal = np.stack((dx, dy, np.ones_like(x)), axis=2)
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        Image.fromarray(np.rint(127.5*(normal+1)).astype("uint8")).save(out / f"T_{role}_N.png")


if __name__ == "__main__":
    generate()
