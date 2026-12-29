"""Channel Way apartment envelopes. See studies/ocean-village/tower-update.md."""

from math import atan2, degrees

import numpy as np

from cityforge.scene.details import Face

from .frontage import DARK, PALE, STEEL, TEAL, deck, glass, panel
from .review import cells

BANANA = "way/395874324"
PIANO = "way/184359496"
COURT = "way/184359507"
NORTH = "way/184359498"
MISTRAL = {"way/217749398", "way/217749937"}
IDS = {BANANA, PIANO, COURT, NORTH, *MISTRAL}
CEDAR = (135, 105, 88)
BRICK = (158, 90, 57)
CHALK = (218, 216, 206)
WOOD = (116, 93, 82)


def _roof(p, h, raster):
    """Fit a continuous roof plane to the dominant band, trimming edge returns."""
    x, y, z = cells(p, raster)
    a = np.column_stack((x, y, np.ones(len(x))))
    keep = np.abs(z - h) < 4
    for _ in range(3):
        if keep.sum() < len(x) // 2:
            raise ValueError("Channel Way roof has no coherent plane")
        fit = np.linalg.lstsq(a[keep], z[keep], rcond=None)[0]
        keep = np.abs(z - a @ fit) < 1.25
    return lambda xy: xy @ fit[:2] + fit[2]


def _restaurant(f, w, z, h, banana):
    """Colonnade and glazed waterside restaurant underneath apartments."""
    n = max(1, round(w / 4.7))
    pitch = w / n
    for j in range(n):
        x = j * pitch
        glass(f, x, z + 0.09, pitch, h - 0.2, 4, TEAL)
        panel(
            f,
            "Shopfronts",
            x,
            z + h * 0.55,
            pitch,
            0.49,
            0.086,
            (143, 37, 28) if banana else DARK,
        )
        f.assembly.group = "Channel_stone"
        f.rect(x + 0.16, z, 0.32, h, 1.05, 0.37, PALE)
        f.rect(x + pitch * 0.5, z + h - 0.15, pitch, 0.15, 0, 1.52, PALE)
        if banana and pitch > 3:
            f.rect(
                x + pitch * 0.5, z + 2.63, pitch - 0.62, 0.11, 0, 1.96, (134, 45, 31)
            )


def _juliet(f, x, z, w, h):
    glass(f, x, z + 0.18, w, h - 0.48, 2, TEAL)
    f.assembly.group = "Balconies"
    f.rect(x + w / 2, z + 0.16, w + 0.16, 0.11, 0, 0.36, DARK)
    f.rect(x + w / 2, z + 1.22, w + 0.16, 0.055, 0.3, 0.06, STEEL)
    for d in np.linspace(x - 0.06, x + w + 0.06, 9):
        f.rect(d, z + 0.27, 0.027, 0.96, 0.31, 0.034, STEEL)


def _apartments(f, w, z, h, floor, total, key, front):
    n = max(1, round(w / 4.15))
    pitch = w / n
    upper = floor >= total - 2
    for j in range(n):
        x = j * pitch
        end = j in (0, n - 1)
        colour = CHALK
        if key in MISTRAL:
            colour = BRICK if j % 3 else CHALK
        elif upper and key != PIANO:
            colour = CEDAR
        elif key != PIANO and not end:
            colour = WOOD if key == BANANA else BRICK
        panel(f, "Channel_cladding", x, z, pitch, h - 0.023, 0.014, colour)
        if key in MISTRAL:
            if pitch > 2 and j % 2 == 0:
                _juliet(f, x + pitch * 0.24, z, pitch * 0.52, h)
            else:
                glass(f, x + 0.2 * pitch, z + 0.25 * h, pitch * 0.6, h * 0.48, 2, TEAL)
        elif (
            front
            and pitch > 2.6
            and not (j == 0 and n > 3 and key != PIANO and not upper)
        ):
            glass(f, x + pitch * 0.13, z + 0.15, pitch * 0.75, h - 0.61, 3, TEAL)
            deck(f, x, z, pitch, 1.48)
        else:
            glass(f, x + pitch * 0.29, z + 0.24 * h, pitch * 0.42, h * 0.43, 2, TEAL)


def _party_wall(key, midpoint):
    # Remove projecting balcony geometry at the three mapped shared edges.
    pairs = (
        (BANANA, COURT, (-34.095, 174.545)),
        (COURT, NORTH, (-45.94, 187.43)),
        ("way/217749398", "way/217749937", (-10.065, 216.235)),
    )
    return any(
        key in (left, right) and np.linalg.norm(midpoint - centre) < 0.05
        for left, right, centre in pairs
    )


def build(m, p, h, tags, raster):
    """Preserve each mapped footprint including the shared Sirocco party walls."""
    from .district import BASE, edges, sheet

    key = tags["osm_id"]
    roof = _roof(p, h, raster)
    eaves = roof(np.asarray(p.exterior.coords))
    # Mistral has five apartment levels over a service plinth. At Sirocco
    # the 5-level tag is inconsistent with both the continuous shed roof over
    # the restaurant and the measured 29 m ridge. Divisions remain estimates.
    floors = {BANANA: 7, PIANO: 8, COURT: 7, NORTH: 6}.get(key, 5)
    ground = 5.25 if key in (BANANA, PIANO, COURT) else 3.55
    top = float(eaves.min()) - 0.14
    step = (top - ground) / floors
    for a, u, w in edges(p.exterior):
        f = Face(m, *a, degrees(atan2(u[1], u[0])))
        front = u[0] > 0.38 or u[1] < -0.68
        panel(f, "Walls", 0, BASE, w, top, 0, DARK)
        shared = _party_wall(key, a + u * w / 2)
        if w > 1.15 and not shared:
            if key in (PIANO, BANANA) and front:
                _restaurant(f, w, BASE, ground, key == BANANA)
            else:
                panel(f, "Channel_stone", 0, BASE, w, ground, 0.015, CHALK)
                glass(
                    f,
                    0.13 * w,
                    BASE + 0.31,
                    0.74 * w,
                    ground - 0.64,
                    max(1, round(w / 1.6)),
                    TEAL,
                )
            for i in range(floors):
                _apartments(f, w, BASE + ground + i * step, step, i, floors, key, front)
        # Gable infill follows the actual roof plane rather than horizon.
        lo, hi = BASE + roof(np.array([a, a + u * w]))
        z = BASE + top
        m.group = "Channel_cladding"
        m.put(
            [f.pos(0, z), f.pos(w, z), f.pos(w, hi), f.pos(0, lo)],
            [[0, 1, 2], [0, 2, 3]],
            CEDAR if key in (BANANA, COURT) else PALE,
        )
        # A continuous fall across Banana Wharf produces a tall triangular
        # return at the quay. Extend the penthouse glazing under the high eave.
        if key in (BANANA, COURT) and not shared and w > 2:
            n = max(1, round(w / 4.15))
            pitch = w / n
            for j in range(n):
                limit = min(lo + (hi - lo) * j / n, lo + (hi - lo) * (j + 1) / n)
                if limit > z + 0.72:
                    glass(
                        f,
                        (j + 0.13) * pitch,
                        z - 0.02,
                        0.75 * pitch,
                        limit - z - 0.42,
                        3,
                        TEAL,
                    )
        if w > 1 and not shared:
            m.group = "Roofline"
            m.beam(f.pos(0, lo - 0.08), f.pos(w, hi - 0.08), 0.18, DARK)
            if key in (BANANA, COURT, PIANO) and front:
                # Cantilevered shading frame above top-floor glazing.
                m.put(
                    [
                        f.pos(0, lo),
                        f.pos(0, lo, 1.55),
                        f.pos(w, hi, 1.55),
                        f.pos(w, hi),
                    ],
                    [[0, 1, 2], [0, 2, 3]],
                    STEEL,
                )
                m.beam(f.pos(0, lo - 0.08, 1.55), f.pos(w, hi - 0.08, 1.55), 0.17, DARK)
    m.group = "Roofs"
    sheet(m, p, lambda v: BASE + roof(v), (115, 118, 118))
    return round(float(eaves.max()), 2)
