"""Retained office grids on individually identified residential conversions."""

from dataclasses import dataclass

import numpy as np

from .district import BASE, QUAD, edges, sheet, surface
from .streets import drawing, panel


@dataclass(frozen=True)
class OfficeGrid:
    bays: int
    upper_floors: int
    entrance: float  # fraction from the viewer's left
    plant: float  # centre of the rooftop enclosure


# Platform Road, looking south. See studies/ocean-village/portcullis.md.
PROFILES = {"way/367779305": OfficeGrid(40, 3, 0.14, 0.79)}
FRAME = (205, 204, 196)
REVEAL = (146, 148, 146)
METAL = (45, 52, 61)
DARK = (29, 35, 45)


def frontage(f, w, h, grid):
    m = f.assembly
    pitch = (w - 1.2) / grid.bays
    plinth = h * 0.215
    step = (h - plinth - 0.56) / grid.upper_floors
    z0 = BASE + plinth
    # Backing and the dark, recessed access level.
    panel(f, w / 2, BASE, w, h, -0.24, DARK, "Joinery")
    door = w * grid.entrance
    for left, right in [(0, door - 1.2), (door + 1.2, w)]:
        m.group = "Joinery"
        f.rect((left + right) / 2, BASE, right - left, plinth, -0.19, 0.11, METAL)
        for x in np.arange(left + 0.07, right - 0.04, 0.145):
            f.rect(x, BASE, 0.047, plinth, -0.08, 0.08, (53, 60, 69))
    for x in (door - 1.20, door + 1.20):
        m.group = "Stonework"
        f.rect(x, BASE, 0.15, plinth, -0.25, 0.26, REVEAL)
    panel(f, door, BASE, 1.91, 2.34, -0.222, FRAME)
    panel(f, door, BASE + 0.05, 1.76, 2.19, -0.21, (53, 75, 85), "Glass")
    panel(f, door, BASE, 0.06, 2.31, -0.19, METAL)
    panel(f, door - 0.11, BASE + 0.83, 0.035, 0.57, -0.18, FRAME)
    m.group = "Stonework"
    f.rect(door, BASE, 2.3, 0.08, -0.24, 0.42, REVEAL)
    # Recessed glazing, dark insulated panels and slim projecting concrete fins.
    for j in range(grid.upper_floors):
        z = z0 + j * step
        m.group = "Stonework"
        f.rect(w / 2, z, w, 0.55, -0.25, 0.27, FRAME)
        for i in range(grid.bays):
            x = 0.6 + (i + 0.5) * pitch
            panel(f, x, z + 0.55, pitch, step - 0.55, -0.164, DARK)
            panel(f, x, z + 0.61, pitch - 0.23, 0.72, -0.15, (37, 45, 58), "Joinery")
            glass = m.rng.choice(
                [(54, 76, 89), (62, 85, 98), (70, 91, 104), (49, 67, 78)]
            )
            panel(f, x, z + 1.39, pitch - 0.24, step - 1.46, -0.15, glass, "Glass")
            panel(f, x, z + step - 0.54, pitch - 0.2, 0.052, -0.13, METAL)
            m.group = "Joinery"
            f.rect(x, z + 0.55, pitch - 0.13, 0.057, -0.17, 0.15, REVEAL)
        m.group = "Stonework"
        for i in range(1, grid.bays):
            f.rect(0.6 + i * pitch, z + 0.55, 0.14, step - 0.55, -0.24, 0.26, FRAME)
        for x in (0.3, w - 0.3):
            f.rect(x, z + 0.55, 0.6, step - 0.55, -0.25, 0.27, FRAME)
    m.group = "Stonework"
    f.rect(w / 2, BASE + h - 0.56, w, 0.56, -0.25, 0.27, FRAME)
    for i in range(1, grid.bays, 2):
        panel(f, 0.6 + i * pitch, BASE + h - 0.56, 0.022, 0.56, 0.023, REVEAL)
    m.group = "Roofs"
    f.rect(w * grid.plant, BASE + h, 5.8, 1.45, -6.3, 4.4, (184, 189, 188))
    f.rect(w * grid.plant, BASE + h + 1.45, 5.94, 0.095, -6.37, 4.54, REVEAL)


def build(m, p, h, eye, grid):
    sides = list(edges(p.exterior))

    # Choose a long wall facing the inspection point, independent of ring start.
    def score(side):
        a, u, w = side
        return w if np.dot(eye - a, [u[1], -u[0]]) > 0 else -w

    front = max(sides, key=score)
    for side in sides:
        a, u, w = side
        f = drawing(m, a, u)
        if side is front:
            frontage(f, w, h, grid)
            continue
        # Unseen returns and rear are provisional. Keep the measured outline.
        m.group = "Stonework"
        m.put(surface(a, u, w, BASE, h), QUAD, FRAME)
        panel(f, w / 2, BASE, w, h * 0.215, 0.012, METAL)
        if w > front[2] * 0.7:
            count = round(w / 1.28)
            step = (h * 0.785 - 0.56) / grid.upper_floors
            for j in range(grid.upper_floors):
                for i in range(count):
                    panel(
                        f,
                        (i + 0.5) * w / count,
                        BASE + h * 0.215 + j * step + 0.55,
                        w / count - 0.23,
                        step - 0.61,
                        0.025,
                        (54, 74, 87),
                        "Glass",
                    )
    m.group = "Roofs"
    sheet(m, p, BASE + h, (101, 103, 103))
