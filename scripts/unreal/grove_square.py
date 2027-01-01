"""Guildhall Square tree rows. See studies/city-centre/grove-square.md."""

from pathlib import Path

import numpy as np

GRID = Path("unreal/CityForge/Content/CityForge/SurveyPortrait02/ground.bin")


def build():
    """Return form, east, north, ground level, yaw, width and height scales."""
    data = GRID.read_bytes()
    count = 4120 * 6880
    cells = np.frombuffer(data, dtype="u1", count=count).reshape(4120, 6880)
    heights = np.frombuffer(data, dtype="<f4", offset=count).reshape(259, 431)

    # The avenue opens out slightly towards Above Bar. Keep clipped crowns
    # below the roofline and the west court free of planting.
    trees = []
    rng = np.random.default_rng(7305572)
    for n in range(6):
        x = -1050.6 + 7 * n
        for side, y in enumerate((1397.2 + 0.4 * n, 1369.98 - 0.22 * n)):
            col, row = int((x + 2240) * 2), int((1600 - y) * 2)
            # Check a 2.5 m square covering both trunk and grille.
            if cells[row - 2 : row + 3, col - 2 : col + 3].any():
                raise ValueError(f"Obstructed tree pit at {(x, y)}")

            # Same NW-SE facets as the terrain and benchmark_props.
            u, v = (2240 + x) / 8, (1600 - y) / 8
            i, j = int(u), int(v)
            u, v = u - i, v - j
            z = float(
                (1 - max(u, v)) * heights[j, i]
                + min(u, v) * heights[j + 1, i + 1]
                + max(u - v, 0) * heights[j, i + 1]
                + max(v - u, 0) * heights[j + 1, i]
            )
            form = 1 if (n + side) % 2 else 3
            yaw = rng.uniform(0, 360)
            width = rng.uniform(0.69, 0.77)
            height = rng.uniform(0.79, 0.86)
            trees.append((form, x, y, z, yaw, width, height))
    return trees
