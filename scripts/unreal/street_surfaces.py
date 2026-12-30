"""Procedural surface modulation and roughness masks for the Southampton street pass."""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

OUT = Path("unreal/CityForge/Saved/StreetInputs")


def generate():
    rng = np.random.default_rng(377)
    OUT.mkdir(parents=True, exist_ok=True)
    n = 1536
    y, x = np.mgrid[:n, :n].astype("f") / n

    def field(f):
        v = map_coordinates(
            rng.standard_normal((f, f), dtype="f"),
            [f * y, f * x],
            order=3,
            mode="grid-wrap",
        )
        return v / np.std(v)

    def save(name, pixels):
        Image.fromarray(np.uint8(255 * np.clip(pixels, 0, 1))).convert("RGB").save(
            OUT / (name + ".png")
        )

    a, b, c, d = [field(i) for i in (5, 13, 49, 180)]
    grit = rng.standard_normal((n, n), dtype="f")
    damp = 0.55 * a + 0.38 * b + 0.21 * c + 0.1 * d + 0.045 * grit
    wet = np.clip((damp + 0.02) * 2.1, 0, 1)
    stone = 0.82 + 0.06 * a + 0.05 * b + 0.036 * c + 0.04 * d + 0.09 * grit
    save("T_Paving", stone)
    # RGB channels are linear outside the sRGB albedo map.
    asphalt = np.stack(
        [
            np.clip(0.81 - 0.66 * wet + 0.035 * grit, 0.115, 0.9),
            np.clip(0.78 + 0.06 * b + 0.07 * c + 0.17 * grit - 0.34 * wet, 0.18, 1),
            np.clip(1 - 0.4 * wet - 0.45 * (grit > 1.1) - 0.25 * (d > 1.15), 0.18, 1),
        ],
        axis=2,
    )
    save("T_AfterRain", asphalt)
    # Two populations of finer irregular blades over the broader variation.
    blades = gaussian_filter(grit, (1.9, 0.38), mode="wrap")
    variation = (
        0.065 * a + 0.07 * b + 0.055 * c + 0.06 * d + 0.22 * blades + 0.08 * grit
    )
    save(
        "T_Verge",
        np.stack(
            [0.72 + variation + 0.065 * b, 0.82 + variation, 0.65 + variation], axis=2
        ),
    )


if __name__ == "__main__":
    generate()
