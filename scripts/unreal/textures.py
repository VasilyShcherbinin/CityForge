"""Build original tileable modulation maps with the same repeat as export.py."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def generate(out):
    modules = json.loads(
        (
            Path(__file__).resolve().parents[2] / "demo/ocean-village/surfaces.json"
        ).read_text()
    )["modules"]
    y, x = (np.indices((512, 512)) + 0.5) / 512
    textures = {}
    for seed, role in enumerate([*modules, "asphalt", "stone", "ground"]):
        rng = np.random.default_rng(231 + seed)
        value = rng.normal(239, 9, x.shape)
        if role in modules:
            dims = modules[role]
            v = y * 16
            u = x * 8 + 0.5 * (np.floor(v) % 2)
            value += rng.normal(0, 6, (16, 8))[v.astype(int), u.astype(int) % 8]
            edge = np.minimum(
                abs((u + 0.5) % 1 - 0.5) * dims["width"],
                abs((v + 0.5) % 1 - 0.5) * dims["height"],
            )
            value -= np.clip(1.5 - 2 * edge / dims["joint"], 0, 1) * (
                65 if role == "tile" else 47
            )
        file = out / f"T_CF_{role}.png"
        Image.fromarray(np.clip(value, 0, 255).astype("uint8")).convert("RGB").save(
            file
        )
        textures[role] = {
            "file": file.name,
            "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
        }
    (out / "textures.json").write_text(json.dumps(textures, indent=2) + "\n")


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
