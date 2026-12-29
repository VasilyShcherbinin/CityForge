"""Moored craft in local metres for a unit overall length, bow towards +X."""

import numpy as np

from cityforge.scene.details import Assembly

WHITE = (237, 241, 236)
NAVY = (32, 58, 83)
GLASS = (38, 69, 83)
TEAK = (170, 134, 97)
STEEL = (154, 166, 171)


def _shell(model, outline, levels, bottom, top):
    """Join successive convex CCW rings, with separate colours for each band."""
    rings = []
    for z, sx, sy, offset, colour in levels:
        ring = [(x * sx + offset, y * sy, z) for x, y in outline]
        if rings:
            n = len(ring)
            faces = []
            for i in range(n):
                j = (i + 1) % n
                faces.extend([(i, j, j + n), (i, j + n, i + n)])
            model.put(rings[-1] + ring, faces, colour)
        rings.append(ring)
    cap = np.array([(0, i, i + 1) for i in range(1, len(outline) - 1)])
    model.put(rings[0], cap[:, ::-1], bottom)
    model.put(rings[-1], cap, top)


def boat(kind: str) -> Assembly:
    """Return a centred yacht. Scale XYZ uniformly by hull length, with Z=0 at water."""
    if kind not in {"sail", "motor", "cruiser"}:
        raise ValueError("unknown boat kind")
    model = Assembly()
    sail = kind == "sail"
    cruiser = kind == "cruiser"
    deck = 0.125 if cruiser else 0.091
    stern = 0.097 if sail else 0.138
    half = [(-0.5, -stern), (-0.23, -0.16), (0.06, -0.157), (0.31, -0.097)]
    hull = half + [(0.5, 0)] + [(x, -y) for x, y in reversed(half)]
    _shell(
        model,
        hull,
        [
            (-0.045, 0.86, 0.70, -0.015, None),
            (0.021, 0.94, 0.87, -0.01, NAVY),
            (deck - 0.009, 0.995, 0.995, 0, WHITE),
            (deck, 1, 1, 0, STEEL if sail else NAVY),
        ],
        NAVY,
        WHITE,
    )
    # Aft cockpit, wraparound windscreen and raked front edge.
    model.box((-0.367, 0, deck + 0.003), (0.204, 0.174, 0.006), TEAK)
    model.box((-0.438, 0, deck + 0.022), (0.045, 0.158, 0.034), WHITE)
    roof = deck + (0.055 if sail else 0.122 if cruiser else 0.089)
    cabin = [
        (-0.24, -0.102),
        (0.162, -0.102),
        (0.265, 0),
        (0.162, 0.102),
        (-0.24, 0.102),
    ]
    _shell(
        model,
        cabin,
        [
            (deck, 1, 1, 0, None),
            (deck + 0.024, 0.96, 0.98, 0, WHITE),
            (roof - 0.009, 0.75, 0.87, -0.018, GLASS),
            (roof, 0.76, 0.9, -0.018, WHITE),
        ],
        WHITE,
        WHITE,
    )
    if sail:
        # Furled mainsail on the boom, headstay, backstay and paired shrouds.
        tip = (0.061, 0, 1.27)
        model.beam((0.061, 0, roof), tip, 0.012, STEEL)
        model.beam((-0.348, 0, 0.257), (0.061, 0, 0.257), 0.027, NAVY)
        model.box((0.061, 0, 0.69), (0.009, 0.218, 0.008), WHITE)
        for x, y in [(-0.468, 0), (0.477, 0), (0.015, -0.142), (0.015, 0.142)]:
            model.beam((x, y, deck), tip, 0.0025, STEEL)
    else:
        # Foredeck sun pad and an aft radar arch with a canvas bimini.
        model.box((0.304, 0, deck + 0.008), (0.084, 0.126, 0.016), TEAK)
        height = roof + (0.083 if cruiser else 0.052)
        for side in (-0.069, 0.069):
            model.beam((-0.146, side, roof), (-0.101, side, height), 0.016, WHITE)
        model.box(
            (-0.092, 0, height), (0.167, 0.173, 0.014), WHITE if cruiser else NAVY
        )
        if cruiser:
            model.box((-0.072, 0, height + 0.018), (0.031, 0.064, 0.024), STEEL)
            model.beam((-0.101, 0, height), (-0.126, 0, height + 0.108), 0.006, WHITE)
    return model
